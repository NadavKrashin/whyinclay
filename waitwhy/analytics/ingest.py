"""Metrics ingestion. Only metrics an API actually returns are stored; everything else stays NULL
("unavailable"), never zero. Each capture is a new snapshot, so platform corrections keep history."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from waitwhy.errors import AuthError, WaitWhyError
from waitwhy.models import AnalyticsSnapshot, PlatformPost, Video
from waitwhy.datasources import platform_name
from waitwhy.notify import alert
from waitwhy.publishing.service import adapter_for, auth_fix, outage_reported
from waitwhy.states import S, transition

FIELDS = ("views", "reach", "likes", "comments", "shares", "saves", "followers_gained", "avg_view_duration_s",
          "avg_pct_viewed", "completion_rate", "estimated_revenue_usd")
# Everything else an adapter returns (stayed_pct, engaged_views, traffic_sources, feed_views, skip_rate,
# total_interactions, ...) is kept in the snapshot's ``raw`` JSON; the retention curve also gets its own column.


def collect(session: Session, cfg: dict, max_age_days: int = 35, min_gap_hours: float = 5) -> dict:
    now = datetime.now(timezone.utc)
    done, skipped, errors = 0, 0, []
    posts = session.execute(select(PlatformPost).where(PlatformPost.published_at.is_not(None),
                                                       PlatformPost.published_at > now - timedelta(days=max_age_days)))
    adapters = {}
    for post in posts.scalars():
        last = session.execute(select(AnalyticsSnapshot).where(AnalyticsSnapshot.platform_post_id == post.id)
                               .order_by(AnalyticsSnapshot.captured_at.desc())).scalars().first()
        if last and (now - last.captured_at) < timedelta(hours=min_gap_hours):
            skipped += 1
            continue
        try:
            adapter = adapters.get(post.platform) or adapter_for(session, cfg, post.platform)
            adapters[post.platform] = adapter
            metrics = {} if post.is_mock and not cfg.get("dry_run_mode") else adapter.fetch_metrics(post.external_id)
        except AuthError as e:
            # Same sign-in as publishing. If the "<platform> is disconnected" alert is already open for
            # this outage, the owner has been told: keep a quiet record instead of a second push.
            name = platform_name(post.platform)
            told = outage_reported(session, post.platform)
            alert(session, "low" if told else "high", "integration",
                  f"{name} numbers are not updating: {name} is disconnected",
                  f"The app could not read the latest {name} numbers because {name} no longer accepts its "
                  f"sign-in. New videos will not post there either until it is reconnected.\n\n"
                  f"{auth_fix(post.platform)}\n\nWhat {name} said: {e}",
                  dedupe_key=f"analytics-auth:{post.platform}", push=not told)
            errors.append(post.platform)
            continue
        except (WaitWhyError, Exception) as e:  # noqa: BLE001 - one platform must not stop the others
            errors.append(f"{post.platform}: {e}")
            continue
        hours = (now - post.published_at).total_seconds() / 3600
        snap = AnalyticsSnapshot(platform_post_id=post.id, captured_at=now, hours_since_publish=round(hours, 2),
                                 is_preliminary=hours < 72, is_mock=post.is_mock, raw=metrics,
                                 supersedes_id=last.id if last else None,
                                 retention_curve=metrics.get("retention_curve") or None,
                                 **{k: metrics.get(k) for k in FIELDS})
        session.add(snap)
        done += 1
        video = session.get(Video, post.video_id)
        if video.state == S.PUBLISHED.value:
            transition(session, video, S.ANALYZING, "agent:analytics", "first analytics snapshot captured")
    if errors:
        alert(session, "low", "analytics", "Analytics collection had errors", "\n".join(map(str, errors)),
              dedupe_key=f"analytics-errors:{now.date()}")
    return {"snapshots": done, "skipped_recent": skipped, "errors": errors}
