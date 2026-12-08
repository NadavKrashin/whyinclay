"""Standardised metrics with fixed observation windows. Never compares a 2-hour-old post with a
month-old one: window metrics are only reported once a post is old enough, else they are None."""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from waitwhy.models import AnalyticsSnapshot, PlatformPost, Video

WINDOWS_H = {"24h": 24, "72h": 72, "7d": 168, "30d": 720}
TOLERANCE_H = 48  # a snapshot up to this many hours after the boundary still counts for the window


def snapshot_at(session: Session, post_id, hours: float) -> AnalyticsSnapshot | None:
    return session.execute(select(AnalyticsSnapshot).where(
        AnalyticsSnapshot.platform_post_id == post_id, AnalyticsSnapshot.hours_since_publish >= hours,
        AnalyticsSnapshot.hours_since_publish <= hours + TOLERANCE_H)
        .order_by(AnalyticsSnapshot.hours_since_publish, AnalyticsSnapshot.captured_at.desc())).scalars().first()


def latest(session: Session, post_id) -> AnalyticsSnapshot | None:
    return session.execute(select(AnalyticsSnapshot).where(AnalyticsSnapshot.platform_post_id == post_id)
                           .order_by(AnalyticsSnapshot.captured_at.desc())).scalars().first()


def per_thousand(num, views):
    if num is None or not views:
        return None
    return round(num / views * 1000, 2)


@dataclass
class PostMetrics:
    post_id: str
    platform: str
    video_id: str
    title: str
    category: str | None
    hook_style: str | None
    animation: str | None
    duration_s: float | None
    windows: dict           # window -> views (None if not yet observable / unavailable)
    latest: dict
    rates: dict
    is_mock: bool
    raw: dict = field(default_factory=dict)   # everything the platform returned at the latest reading
    published_at: datetime | None = None


def post_metrics(session: Session, post: PlatformPost) -> PostMetrics:
    video = session.get(Video, post.video_id)
    windows = {}
    for name, h in WINDOWS_H.items():
        s = snapshot_at(session, post.id, h)
        windows[name] = s.views if s else None
    last = latest(session, post.id)
    lt = {k: getattr(last, k) for k in ("views", "likes", "comments", "shares", "saves", "followers_gained",
                                         "avg_view_duration_s", "avg_pct_viewed", "hours_since_publish")} if last else {}
    v = lt.get("views")
    rates = {f"{k}_per_1k": per_thousand(lt.get(k), v) for k in ("likes", "shares", "comments", "saves",
                                                                  "followers_gained")} if lt else {}
    from waitwhy.models import VideoVersion
    vv = session.get(VideoVersion, video.current_version_id) if video.current_version_id else None
    return PostMetrics(str(post.id), post.platform, str(video.id), video.title, video.category, video.hook_style,
                       video.animation_technique, vv.duration_s if vv else None, windows, lt, rates, post.is_mock,
                       dict(last.raw or {}) if last else {}, post.published_at)


def all_post_metrics(session: Session, include_mock: bool = False) -> list[PostMetrics]:
    q = select(PlatformPost).where(PlatformPost.is_public.is_(True))
    if not include_mock:
        q = q.where(PlatformPost.is_mock.is_(False))
    return [post_metrics(session, p) for p in session.execute(q).scalars()]


def cohort_stats(rows: list[PostMetrics], key: str, window: str = "7d", min_n: int = 5) -> list[dict]:
    """Median views per cohort, per platform (platforms are never pooled)."""
    groups: dict[tuple, list[float]] = {}
    for r in rows:
        val = r.windows.get(window)
        if val is None:
            continue
        groups.setdefault((r.platform, getattr(r, key) or "unknown"), []).append(val)
    out = []
    for (platform, cohort), vals in sorted(groups.items()):
        out.append({"platform": platform, "cohort": cohort, "n": len(vals), "median": statistics.median(vals),
                    "p25": statistics.quantiles(vals, n=4)[0] if len(vals) >= 4 else None,
                    "p75": statistics.quantiles(vals, n=4)[2] if len(vals) >= 4 else None,
                    "sufficient": len(vals) >= min_n})
    return out


def platform_baselines(rows: list[PostMetrics], window: str = "7d") -> dict:
    out = {}
    for platform in sorted({r.platform for r in rows}):
        vals = [r.windows[window] for r in rows if r.platform == platform and r.windows.get(window) is not None]
        out[platform] = {"n": len(vals), "median_views": statistics.median(vals) if vals else None}
    return out


def relative_to_baseline(row: PostMetrics, baselines: dict, window: str = "7d") -> float | None:
    b = baselines.get(row.platform, {}).get("median_views")
    v = row.windows.get(window)
    if not b or v is None:
        return None
    return round(v / b, 2)


def views_timeline(session: Session, days: int = 60) -> dict:
    """Total views per platform over time: each post's newest reading per bucket, carried forward over buckets
    without a reading, then summed. Buckets are 6 hours while the history is under a week, else days (UTC).
    Before a post's first reading it counts nothing. Labels are ISO timestamps of each bucket's start."""
    from datetime import datetime, timedelta, timezone
    since = datetime.now(timezone.utc) - timedelta(days=days)
    snaps = session.execute(select(PlatformPost.platform, AnalyticsSnapshot.platform_post_id, AnalyticsSnapshot.captured_at,
                                   AnalyticsSnapshot.views)
                            .join(PlatformPost, PlatformPost.id == AnalyticsSnapshot.platform_post_id)
                            .where(AnalyticsSnapshot.is_mock.is_(False), AnalyticsSnapshot.views.is_not(None),
                                   AnalyticsSnapshot.captured_at >= since)
                            .order_by(AnalyticsSnapshot.captured_at)).all()
    if not snaps:
        return {"days": [], "series": {}}
    span = datetime.now(timezone.utc) - snaps[0][2]
    step = timedelta(hours=6) if span < timedelta(days=7) else timedelta(days=1)

    def bucket(t: datetime) -> datetime:
        t = t.astimezone(timezone.utc)
        if step == timedelta(days=1):
            return t.replace(hour=0, minute=0, second=0, microsecond=0)
        return t.replace(hour=t.hour - t.hour % 6, minute=0, second=0, microsecond=0)

    per_post: dict = {}   # post -> (platform, {bucket: views})
    for platform, pid, at, views in snaps:
        per_post.setdefault(pid, (platform, {}))[1][bucket(at)] = views
    first = min(min(d) for _, d in per_post.values())
    last = max(bucket(datetime.now(timezone.utc)), max(max(d) for _, d in per_post.values()))
    day_list = [first + step * i for i in range(int((last - first) / step) + 1)]
    series: dict[str, list[int]] = {}
    for platform, by_day in per_post.values():
        row = series.setdefault(platform, [0] * len(day_list))
        cur = None
        for i, d in enumerate(day_list):
            cur = by_day.get(d, cur)
            row[i] += cur or 0
    return {"days": [d.isoformat() for d in day_list], "step_h": int(step.total_seconds() // 3600),
            "series": dict(sorted(series.items()))}


def views_by_video(rows: list[PostMetrics]) -> list[dict]:
    """Latest views per video, split by platform, biggest first."""
    vids: dict[str, dict] = {}
    for r in rows:
        v = vids.setdefault(r.video_id, {"video_id": r.video_id, "title": r.title, "platforms": {}, "total": 0})
        views = r.latest.get("views")
        if views is not None:
            v["platforms"][r.platform] = v["platforms"].get(r.platform, 0) + views
            v["total"] += views
    return sorted(vids.values(), key=lambda v: -v["total"])


def totals(rows: list[PostMetrics]) -> dict:
    """Sum of each latest metric across posts; None when no post reports it (never a fake zero)."""
    out = {}
    for k in ("views", "likes", "comments", "shares", "saves", "followers_gained"):
        vals = [r.latest.get(k) for r in rows if r.latest.get(k) is not None]
        out[k] = sum(vals) if vals else None
    return out


def per_video_chart(rows: list[PostMetrics], section: str, key: str) -> dict | None:
    """Bar-chart data for one metric: a label per video, a series per platform (None where not reported)."""
    have = [r for r in rows if getattr(r, section).get(key) is not None]
    if not have:
        return None
    from waitwhy.datasources import platform_name
    titles = list(dict.fromkeys(r.title for r in have))
    platforms = sorted({r.platform for r in have})
    value = {(r.title, r.platform): getattr(r, section).get(key) for r in have}
    return {"labels": [t if len(t) <= 34 else t[:33] + "…" for t in titles], "platforms": platforms,
            "series": [{"label": platform_name(p), "color": f"--c-{p}", "data": [value.get((t, p)) for t in titles]}
                       for p in platforms]}


def _number(v) -> float | None:
    """A number from a snapshot's raw JSON, or None for anything else (missing, null, text)."""
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def pilot_targets(cfg: dict) -> dict:
    """The owner's pilot bar from config (``pilot_targets``). Instagram's is given as a highest skip rate;
    "stayed" is the other side of it (100 - skip). A missing value means "no target": nothing is marked."""
    t = cfg.get("pilot_targets") or {}
    skip_max = _number(t.get("instagram_skip_rate_max"))
    return {"stayed_min": {"youtube": _number(t.get("youtube_stayed_pct_min")),
                           "instagram": 100 - skip_max if skip_max is not None else None},
            "skip_max": skip_max, "follows_per_1k_min": _number(t.get("follows_per_1000_views_min"))}


def scorecard(rows: list[PostMetrics], targets: dict) -> list[dict]:
    """"Did people stay?": one line per video and platform, newest first, from each post's latest reading.

    Anything the platform did not report stays None (shown as a dash), never zero. Platforms that report
    neither views nor "stayed" for a post (TikTok posted by hand) are left out."""
    out = []
    for r in rows:
        raw, lt = r.raw or {}, r.latest or {}
        views, stayed = lt.get("views"), _number(raw.get("stayed_pct"))
        if views is None and r.platform not in ("youtube", "instagram"):
            continue
        watched = lt.get("avg_pct_viewed")
        if watched is None and r.platform == "instagram" and lt.get("avg_view_duration_s") is not None and r.duration_s:
            watched = lt["avg_view_duration_s"] / r.duration_s * 100
        target = targets["stayed_min"].get(r.platform)
        followers = lt.get("followers_gained") if r.platform == "youtube" else None
        per_1k = per_thousand(followers, views)
        f_min = targets.get("follows_per_1k_min")
        out.append({
            "video_id": r.video_id, "title": r.title, "platform": r.platform, "published_at": r.published_at,
            "views": views, "stayed_pct": stayed, "stayed_target": target,
            "stayed_met": stayed >= target if stayed is not None and target is not None else None,
            "watched_pct": watched, "shares": lt.get("shares"),
            "followers": followers, "followers_per_1k": per_1k,
            "followers_met": per_1k >= f_min if per_1k is not None and f_min is not None else None,
            "feed_views": _number(raw.get("feed_views")) if r.platform == "youtube" else None,
        })
    return sorted(out, key=lambda x: (x["published_at"] is not None, x["published_at"] or 0, x["platform"]),
                  reverse=True)
