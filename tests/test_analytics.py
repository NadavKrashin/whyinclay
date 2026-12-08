from datetime import datetime, timedelta, timezone

from tests import factories as f
from waitwhy.analytics import metrics as m
from waitwhy.errors import AuthError
from waitwhy.models import AnalyticsSnapshot, Notification, PlatformPost, PublicationJob


def _post(session, cfg, platform="youtube", age_h=200):
    v = f.ready_video(session, cfg)
    pj = PublicationJob(video_id=v.id, video_version_id=v.current_version_id, platform=platform,
                        idempotency_key=f"pub:{v.id}:{platform}", status="published", dry_run=False)
    session.add(pj)
    session.flush()
    p = PlatformPost(publication_job_id=pj.id, video_id=v.id, platform=platform, external_id=str(v.id),
                     privacy_status="public", is_public=True,
                     published_at=datetime.now(timezone.utc) - timedelta(hours=age_h))
    session.add(p)
    session.flush()
    return p


def test_window_metrics_only_when_observable(session, cfg):
    p = _post(session, cfg, age_h=30)
    session.add(AnalyticsSnapshot(platform_post_id=p.id, hours_since_publish=26, views=1000, likes=50))
    session.flush()
    pm = m.post_metrics(session, p)
    assert pm.windows["24h"] == 1000
    assert pm.windows["7d"] is None          # a 30-hour-old post has no 7-day value yet
    assert pm.rates["likes_per_1k"] == 50.0


def test_unavailable_metrics_stay_null_not_zero(session, cfg):
    p = _post(session, cfg)
    session.add(AnalyticsSnapshot(platform_post_id=p.id, hours_since_publish=170, views=500, saves=None))
    session.flush()
    pm = m.post_metrics(session, p)
    assert pm.latest["saves"] is None and pm.rates["saves_per_1k"] is None


def test_cohorts_flag_small_samples_and_never_pool_platforms(session, cfg):
    for plat in ("youtube", "instagram"):
        p = _post(session, cfg, platform=plat)
        session.add(AnalyticsSnapshot(platform_post_id=p.id, hours_since_publish=170, views=100))
    session.flush()
    rows = m.all_post_metrics(session)
    stats = m.cohort_stats(rows, "category")
    assert {s["platform"] for s in stats} == {"youtube", "instagram"}
    assert all(not s["sufficient"] for s in stats)


def test_views_timeline_sums_posts_and_carries_readings_forward(session, cfg):
    now = datetime.now(timezone.utc)
    a, b = _post(session, cfg, age_h=30), _post(session, cfg, age_h=30)
    session.add_all([
        AnalyticsSnapshot(platform_post_id=a.id, captured_at=now - timedelta(hours=24), hours_since_publish=6, views=100),
        AnalyticsSnapshot(platform_post_id=a.id, captured_at=now - timedelta(hours=1), hours_since_publish=29, views=300),
        AnalyticsSnapshot(platform_post_id=b.id, captured_at=now - timedelta(hours=12), hours_since_publish=18, views=50),
    ])
    session.flush()
    t = m.views_timeline(session)
    assert t["step_h"] == 6                      # short history: 6-hour buckets
    yt = t["series"]["youtube"]
    assert yt[0] == 100                          # only post a has a reading yet
    assert yt[-1] == 350                         # a's newest (300) + b carried forward (50)
    assert yt == sorted(yt)                      # carrying forward never dips


def test_totals_stay_none_when_no_post_reports_a_metric(session, cfg):
    p = _post(session, cfg)
    session.add(AnalyticsSnapshot(platform_post_id=p.id, hours_since_publish=170, views=500, likes=10))
    session.flush()
    t = m.totals(m.all_post_metrics(session))
    assert t["views"] == 500 and t["likes"] == 10 and t["saves"] is None


# ---------------------------------------------------------------- "did people stay" (2026-12-08)
YT_RAW = {"views": 1900, "likes": 40, "shares": 7, "followers_gained": 2, "avg_pct_viewed": 38.2,
          "engaged_views": 842, "analytics_views": 1818, "stayed_pct": 46.3, "feed_views": 1703,
          "traffic_sources": {"SHORTS": 1703, "YT_SEARCH": 74}, "relative_retention_mid": 0.41,
          "retention_curve": [[0.01, 1.19, 0.9], [0.06, 0.7, 0.5]]}


def _adapter(monkeypatch, result):
    from waitwhy.analytics import ingest

    class A:
        def fetch_metrics(self, _):
            if isinstance(result, Exception):
                raise result
            return result
    monkeypatch.setattr(ingest, "adapter_for", lambda *a: A())
    return ingest


def test_collect_keeps_new_metrics_in_raw_and_the_curve_in_its_column(session, cfg, monkeypatch):
    p = _post(session, cfg)
    ingest = _adapter(monkeypatch, YT_RAW)
    assert ingest.collect(session, cfg)["snapshots"] == 1
    snap = m.latest(session, p.id)
    assert snap.views == 1900 and snap.shares == 7 and snap.avg_pct_viewed == 38.2   # FIELDS as before
    assert snap.raw["stayed_pct"] == 46.3 and snap.raw["traffic_sources"]["SHORTS"] == 1703
    assert snap.retention_curve == [[0.01, 1.19, 0.9], [0.06, 0.7, 0.5]]
    # a reading without a curve (too few views) leaves the column empty rather than storing []
    q = _post(session, cfg)
    _adapter(monkeypatch, {"views": 3})
    ingest.collect(session, cfg)
    snap = m.latest(session, q.id)
    assert snap.retention_curve is None and snap.raw == {"views": 3} and snap.shares is None


def test_scorecard_marks_stayed_against_the_pilot_targets(session, cfg):
    targets = m.pilot_targets(cfg)
    assert targets["stayed_min"] == {"youtube": 60, "instagram": 70} and targets["follows_per_1k_min"] == 1
    old = _post(session, cfg, platform="youtube", age_h=400)                 # read before the new metrics existed
    session.add(AnalyticsSnapshot(platform_post_id=old.id, hours_since_publish=390, views=500, shares=1,
                                  raw={"views": 500, "shares": 1}))
    yt = _post(session, cfg, platform="youtube", age_h=200)
    session.add(AnalyticsSnapshot(platform_post_id=yt.id, hours_since_publish=190, views=1900, shares=7,
                                  followers_gained=2, avg_pct_viewed=38.2, raw=YT_RAW))
    ig = _post(session, cfg, platform="instagram", age_h=100)                # the factory's video is 56 s long
    session.add(AnalyticsSnapshot(platform_post_id=ig.id, hours_since_publish=90, views=900, shares=4,
                                  avg_view_duration_s=14.0, raw={"skip_rate": 25.0, "stayed_pct": 75.0}))
    tt = _post(session, cfg, platform="tiktok", age_h=50)                    # posted by hand: nothing is collected
    session.add(AnalyticsSnapshot(platform_post_id=tt.id, hours_since_publish=40, raw={}))
    session.flush()
    card = m.scorecard(m.all_post_metrics(session), targets)
    assert [r["platform"] for r in card] == ["instagram", "youtube", "youtube"]          # newest first, no TikTok
    i, y, o = card
    assert (i["stayed_pct"], i["stayed_met"], i["watched_pct"], i["shares"]) == (75.0, True, 25.0, 4)
    assert i["followers"] is None and i["feed_views"] is None                             # YouTube-only columns
    assert (y["stayed_pct"], y["stayed_target"], y["stayed_met"]) == (46.3, 60, False)
    assert (y["views"], y["watched_pct"], y["followers"], y["feed_views"]) == (1900, 38.2, 2, 1703)
    assert y["followers_per_1k"] == 1.05 and y["followers_met"] is True
    assert o["views"] == 500 and o["stayed_pct"] is None and o["stayed_met"] is None      # dashes, never zero
    assert o["followers"] is None and o["followers_met"] is None and o["feed_views"] is None
    # without targets in config nothing is marked
    bare = m.scorecard(m.all_post_metrics(session), m.pilot_targets({}))
    assert all(r["stayed_met"] is None and r["followers_met"] is None for r in bare)


def test_stats_sign_in_alert_is_not_a_second_push_for_the_same_outage(session, cfg, monkeypatch):
    from waitwhy.notify import alert
    _post(session, cfg, platform="youtube")
    ingest = _adapter(monkeypatch, AuthError("YouTube refresh token expired or revoked - reconnect the channel"))
    # no publishing alert open: the owner hears about it, in plain words and with the fix
    assert ingest.collect(session, cfg)["errors"] == ["youtube"]
    n = session.query(Notification).filter_by(dedupe_key="analytics-auth:youtube").one()
    assert n.title == "YouTube numbers are not updating: YouTube is disconnected"
    assert n.severity == "high" and n.status == "sent" and "scripts/youtube_auth.py" in n.body
    ingest.collect(session, cfg, min_gap_hours=0)                              # next run: collapsed, not re-sent
    assert session.query(Notification).filter_by(dedupe_key="analytics-auth:youtube").one().occurrences == 2
    # the publishing alert for that platform is already open: only a quiet record is kept
    session.query(Notification).delete()
    alert(session, "high", "integration", "YouTube is disconnected: 6 videos waiting, nothing posted for 12 days",
          "fix", dedupe_key="auth:youtube")
    ingest.collect(session, cfg, min_gap_hours=0)
    n = session.query(Notification).filter_by(dedupe_key="analytics-auth:youtube").one()
    assert (n.severity, n.status, n.is_incident) == ("low", "batched", False)
    # an alert left unacknowledged from an outage that was fixed since (a video got through) does not count
    from datetime import timedelta
    session.query(Notification).delete()
    old = alert(session, "high", "integration", "YouTube is disconnected: 1 video waiting", "fix",
                dedupe_key="auth:youtube")
    old.created_at = datetime.now(timezone.utc) - timedelta(days=20)        # _post() published 200 h ago
    session.flush()
    ingest.collect(session, cfg, min_gap_hours=0)
    assert session.query(Notification).filter_by(dedupe_key="analytics-auth:youtube").one().severity == "high"
    # another platform's outage does not silence this one
    session.query(Notification).delete()
    alert(session, "high", "integration", "Instagram is disconnected", "fix", dedupe_key="auth:instagram")
    ingest.collect(session, cfg, min_gap_hours=0)
    assert session.query(Notification).filter_by(dedupe_key="analytics-auth:youtube").one().severity == "high"
