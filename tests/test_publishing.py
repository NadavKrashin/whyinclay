import pytest
from datetime import datetime, timezone

from tests import factories as f
from tests.conftest import set_setting
from waitwhy.errors import AuthError, PolicyError, TransientError
from waitwhy.jobs.worker import Worker
from waitwhy.models import Notification, PlatformPost, PublicationJob, Video, WorkflowJob
from waitwhy.publishing import adapters as ad
from waitwhy.publishing import service as pub
from waitwhy.settings import get_config


@pytest.fixture(autouse=True)
def all_platforms_on(session):
    """These tests cover all four adapters; the live config may have some switched off."""
    set_setting(session, "platforms", {p: {"enabled": True} for p in ("youtube", "instagram", "facebook", "tiktok")})


def _publish_all(session):
    for j in session.query(WorkflowJob).filter_by(type="publish", status="queued").all():
        j.run_at = datetime.now(timezone.utc)
    session.commit()
    Worker(worker_id="t", types=["publish"]).run_until_idle()
    session.expire_all()


def test_independent_platform_statuses(session, cfg):
    """Video OK; Instagram fails; YouTube succeeds; TikTok needs manual action."""
    set_setting(session, "mock_publish_scenario", {"youtube": "ok", "instagram": "fail_permanent",
                                                   "facebook": "ok", "tiktok": "manual"})
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    session.commit()
    _publish_all(session)
    st = {j.platform: j.status for j in session.query(PublicationJob).all()}
    assert st == {"youtube": "published", "instagram": "failed", "facebook": "published",
                  "tiktok": "manual_action_required"}
    assert session.query(PlatformPost).count() == 2
    assert session.get(Video, v.id).state == "PUBLISHED"
    assert session.query(WorkflowJob).filter_by(type="publish", status="dead").count() == 1


def test_no_public_post_means_not_published(session, cfg):
    set_setting(session, "mock_publish_scenario", {"youtube": "private", "instagram": "fail_permanent",
                                                   "facebook": "fail_permanent", "tiktok": "manual"})
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    session.commit()
    _publish_all(session)
    v = session.get(Video, v.id)
    assert v.state == "BLOCKED"            # a private upload is never reported as a publication
    assert "youtube=private_uploaded" in v.blocked_reason
    tj = session.query(PublicationJob).filter_by(platform="tiktok").one()
    pub.mark_manually_published(session, tj, "https://www.tiktok.com/@waitwhy/video/1", None, "user:test")
    session.commit()
    assert session.get(Video, v.id).state == "PUBLISHED"


def test_duplicate_publication_is_prevented(session, cfg):
    set_setting(session, "mock_publish_scenario", {"youtube": "ok"})
    v = f.ready_video(session, cfg)
    c = get_config(session)
    pub.schedule_video(session, c, v, "test")
    pub.schedule_video(session, c, v, "test")   # scheduling twice: still one job per platform
    session.commit()
    assert session.query(PublicationJob).filter_by(platform="youtube").count() == 1
    pj = session.query(PublicationJob).filter_by(platform="youtube").one()
    calls = []
    orig = ad.MockAdapter.publish
    ad.MockAdapter.publish = lambda self, req: calls.append(1) or orig(self, req)
    try:
        assert pub.publish(session, c, pj) == "published"
        assert pub.publish(session, c, pj) == "published"   # retry of a finished job is a no-op
    finally:
        ad.MockAdapter.publish = orig
    assert len(calls) == 1
    assert session.query(PlatformPost).filter_by(platform="youtube").count() == 1


def test_interrupted_upload_is_not_blindly_retried(session, cfg):
    v = f.ready_video(session, cfg)
    c = get_config(session)
    pub.schedule_video(session, c, v, "test")
    pj = session.query(PublicationJob).filter_by(platform="youtube").one()
    pj.status = "uploading"                      # worker died mid-upload
    session.commit()
    assert pub.publish(session, c, pj) == "blocked"
    assert any("Verify youtube upload" in n.title for n in session.query(Notification).all())


def test_failed_upload_retries_then_succeeds(session, cfg):
    set_setting(session, "mock_publish_scenario", {"youtube": "fail_transient"})
    v = f.ready_video(session, cfg)
    c = get_config(session)
    pub.schedule_video(session, c, v, "test")
    pj = session.query(PublicationJob).filter_by(platform="youtube").one()
    with pytest.raises(TransientError):
        pub.publish(session, c, pj)
    assert pj.status == "scheduled" and pj.attempts == 1
    set_setting(session, "mock_publish_scenario", {"youtube": "ok"})
    assert pub.publish(session, get_config(session), pj) == "published"


def test_expired_auth_fails_fast_and_alerts(session, cfg):
    set_setting(session, "mock_publish_scenario", {"instagram": "fail_auth"})
    v = f.ready_video(session, cfg)
    c = get_config(session)
    pub.schedule_video(session, c, v, "test")
    pj = session.query(PublicationJob).filter_by(platform="instagram").one()
    with pytest.raises(AuthError):
        pub.publish(session, c, pj)
    assert pj.status == "failed" and pj.error_class == "auth"
    assert any("Instagram is disconnected" in n.title for n in session.query(Notification).all())


def test_youtube_expired_refresh_token(monkeypatch):
    class R:
        status_code, text = 400, '{"error":"invalid_grant"}'
    monkeypatch.setattr(ad.httpx, "post", lambda *a, **k: R())
    with pytest.raises(AuthError, match="expired or revoked"):
        ad.YouTubeAdapter("id", "secret", "refresh", "api")._token()


def test_meta_expired_token_is_an_auth_error():
    """Meta answers an expired token with HTTP 400 + code 190; that must raise the disconnect alert path."""
    import json

    class R:
        def __init__(self, code, body):
            self.status_code, self.text = code, json.dumps(body)

        def json(self):
            return json.loads(self.text)
    with pytest.raises(AuthError, match="expired or invalid"):
        ad._raise_for(R(400, {"error": {"type": "OAuthException", "code": 190, "message": "token expired"}}), "ig")
    with pytest.raises(ad.PermanentError):
        ad._raise_for(R(400, {"error": {"type": "OAuthException", "code": 100, "message": "bad metric"}}), "ig")


def test_publication_requires_human_approval(session, cfg):
    v = f.ready_video(session, cfg, approved=False)
    with pytest.raises(PolicyError, match="approval"):
        pub.schedule_video(session, cfg, v, "test")


def test_live_mode_refuses_non_publishable_version(session, cfg):
    set_setting(session, "dry_run_mode", False)
    v = f.ready_video(session, cfg, publishable=False)
    with pytest.raises(PolicyError, match="not publishable"):
        pub.schedule_video(session, get_config(session), v, "test")


def test_tiktok_defaults_to_manual_handoff():
    out = ad.TikTokAdapter("", audited=False, mode="pending_compliance_review").publish(None)
    assert out.status == "manual_action_required" and not out.is_public


def test_supervised_mode_never_auto_approves(session, cfg):
    from waitwhy.pipeline import _auto_approvable
    v = f.ready_video(session, cfg, approved=False)
    c = dict(cfg, operating_mode="supervised", content_approval_required=False, auto_publish_enabled=True)

    class Rv:
        passed, score = True, 100
    assert _auto_approvable(session, c, v, Rv()) is False
    c2 = dict(cfg, operating_mode="controlled", content_approval_required=False, auto_publish_enabled=True)
    assert _auto_approvable(session, c2, v, Rv()) is True
    v.is_sponsored = True
    assert _auto_approvable(session, c2, v, Rv()) is False   # sponsored content always needs a human


def test_imported_episode_uses_its_cdn_copy_for_instagram():
    class NoPublicStorage:
        def public_url(self, key, expires_s=3600):
            return None

    class Bucket:
        def public_url(self, key, expires_s=3600):
            return f"https://media.example/{key}"

    from waitwhy.models import VideoVersion
    cdn = "https://d2ol7oe51mr4n9.cloudfront.net/u/ep1.mp4"
    imported = VideoVersion(storage_key="videos/x/v1.mp4", manifest={"source_url": cdn})
    rendered = VideoVersion(storage_key="videos/y/v1.mp4", manifest={})
    assert pub.public_video_url(NoPublicStorage(), imported) == cdn
    assert pub.public_video_url(NoPublicStorage(), rendered) is None
    assert pub.public_video_url(Bucket(), imported) == cdn               # the QC'd CDN copy comes first
    assert pub.public_video_url(Bucket(), rendered) == "https://media.example/videos/y/v1.mp4"

    class LanServer:  # PUBLIC_BASE_URL=http://mac.local:8000: unreachable for Instagram (2026-10-16)
        def public_url(self, key, expires_s=3600):
            return f"http://atlass-mac-mini.local:8000/public-media/{key}"
    assert pub.public_video_url(LanServer(), imported) == cdn
    assert pub.public_video_url(LanServer(), rendered) is None
    assert pub.public_video_url(NoPublicStorage(),
                                VideoVersion(storage_key="k", manifest={"source_url": "file:///tmp/a.mp4"})) is None


def test_job_scheduled_in_dry_run_publishes_live_after_switch(session, cfg, monkeypatch):
    """Owner turns dry-run off after a video was scheduled: the post is real, so it is recorded as real."""
    set_setting(session, "mock_publish_scenario", {"youtube": "ok"})
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    session.commit()
    pj = session.query(PublicationJob).filter_by(platform="youtube").one()
    assert pj.dry_run
    set_setting(session, "dry_run_mode", False)
    live = get_config(session)
    seen = []
    monkeypatch.setattr(pub, "adapter_for", lambda s, c, p: seen.append(c["dry_run_mode"])
                        or ad.MockAdapter(p, {"youtube": "ok"}))
    assert pub.publish(session, live, pj) == "published"
    assert seen == [False] and pj.dry_run is False
    assert session.query(PlatformPost).filter_by(platform="youtube").one().is_mock is False


def test_job_for_platform_switched_off_after_scheduling_is_cancelled(session, cfg):
    set_setting(session, "mock_publish_scenario", {"facebook": "ok"})
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    session.commit()
    set_setting(session, "platforms", {"facebook": {"enabled": False}})
    pj = session.query(PublicationJob).filter_by(platform="facebook").one()
    assert pub.publish(session, get_config(session), pj) == "cancelled"
    assert session.query(PlatformPost).filter_by(platform="facebook").count() == 0
    assert session.query(Notification).count() == 0


def test_database_times_are_utc_and_calendar_shows_owner_time(session, cfg):
    from fastapi.testclient import TestClient
    from sqlalchemy import text

    from waitwhy.api.app import app
    assert session.execute(text("SHOW timezone")).scalar() == "UTC"
    v = f.ready_video(session, cfg)
    from datetime import timedelta
    from zoneinfo import ZoneInfo
    at = (datetime.now(timezone.utc) + timedelta(days=1)).replace(hour=16, minute=0, second=0, microsecond=0)
    pub.schedule_video(session, get_config(session), v, "test", at=at)   # the calendar shows the last 7 days on
    session.commit()
    local = at.astimezone(ZoneInfo("Asia/Jerusalem")).strftime("%H:%M")  # 19:00 in summer, 18:00 in winter
    r = TestClient(app).get("/calendar", auth=("ceo", "test-pass"))
    assert r.status_code == 200 and f"{local} Jerusalem · 16:00 UTC" in r.text


def test_manual_action_alert_links_to_the_dashboard(session, cfg):
    set_setting(session, "mock_publish_scenario", {"tiktok": "manual"})
    set_setting(session, "dry_run_mode", False)
    set_setting(session, "dashboard_url", "https://studio.example/")
    v = f.ready_video(session, cfg)
    c = get_config(session)
    pub.schedule_video(session, c, v, "test")
    pj = session.query(PublicationJob).filter_by(platform="tiktok").one()
    orig = pub.adapter_for
    pub.adapter_for = lambda s, cc, p: ad.MockAdapter(p, {"tiktok": "manual"})
    try:
        assert pub.publish(session, c, pj) == "manual_action_required"
    finally:
        pub.adapter_for = orig
    n = session.query(Notification).filter(Notification.title.like("Action needed: tiktok%")).one()
    assert n.severity == "high" and "\n\nOpen: https://studio.example/calendar" in n.body


def test_platform_switched_back_on_catches_up_missed_videos(session, cfg):
    set_setting(session, "platforms", {"instagram": {"enabled": False}})
    first, second = f.ready_video(session, cfg), f.ready_video(session, cfg)
    c = get_config(session)
    pub.schedule_video(session, c, first, "test")
    session.commit()
    ig = session.query(PublicationJob).filter_by(video_id=first.id, platform="instagram").one_or_none()
    assert ig is None                                   # scheduled while Instagram was off
    other = session.query(PublicationJob).filter_by(video_id=first.id, platform="youtube").one()
    pub.schedule_video(session, get_config(session), second, "test")
    set_setting(session, "platforms", {"instagram": {"enabled": True}})
    session.commit()
    # second video's Instagram job existed only as one cancelled because the platform was off
    sec = session.query(PublicationJob).filter_by(video_id=second.id, platform="youtube").one()
    pj2 = PublicationJob(video_id=second.id, video_version_id=sec.video_version_id, platform="instagram",
                         idempotency_key=f"pub:{second.id}:instagram", status="cancelled", scheduled_at=sec.scheduled_at,
                         last_error=f"instagram {pub.SWITCHED_OFF}", metadata_={})
    session.add(pj2)
    session.commit()
    out = pub.catch_up_platforms(session, get_config(session))
    assert len(out) == 2 and all(":instagram@" in o for o in out)
    jobs = session.query(PublicationJob).filter_by(platform="instagram").all()
    assert {j.status for j in jobs} == {"scheduled"}
    slots = {j.scheduled_at for j in jobs} | {other.scheduled_at, sec.scheduled_at}
    assert len(slots) == 4                              # each catch-up post gets its own free slot
    assert pub.catch_up_platforms(session, get_config(session)) == []   # idempotent


def test_owner_cancelled_job_is_not_revived(session, cfg):
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    pj = session.query(PublicationJob).filter_by(platform="instagram").one()
    pj.status = "cancelled"
    session.commit()
    assert pub.catch_up_platforms(session, get_config(session)) == []


def test_post_text_merges_dedupes_and_caps_hashtags():
    tags = ["#shorts", "#traffic", "#science", "#physics", "#claymation", "#cars"]
    cap = "The jam with no cause. #shorts #traffic #science #physics #claymation"
    tt = ad.post_text(cap, tags, "tiktok")
    assert tt == "The jam with no cause.\n\n#traffic #science #physics #claymation #cars"
    yt = ad.post_text(cap, tags, "youtube")
    assert yt.split("\n\n")[1].split() == ["#shorts", "#traffic", "#science", "#physics", "#claymation"]
    assert ad.post_text("Plain caption", [], "instagram") == "Plain caption"


def test_tiktok_package_has_portrait_cover_and_five_tags(session, cfg, tmp_path):
    import io
    import zipfile

    from fastapi.testclient import TestClient
    from PIL import Image

    from waitwhy.api.app import app
    from waitwhy.providers import registry
    v = f.ready_video(session, cfg)
    store = registry.storage(cfg)
    thumb = tmp_path / "thumb.png"
    Image.new("RGB", (5504, 3072), (90, 160, 220)).save(thumb)
    vv = session.get(f.VideoVersion, v.current_version_id)
    vv.thumbnail_key = store.put_file(thumb, f"videos/{v.slug}/thumb.png")
    v.publish_metadata = {**v.publish_metadata, "tiktok_caption": "Why jams happen. #shorts #traffic #science",
                          "hashtags": ["#shorts", "#traffic", "#science", "#physics", "#claymation", "#cars"]}
    pub.schedule_video(session, get_config(session), v, "test")
    session.commit()
    pj = session.query(PublicationJob).filter_by(platform="tiktok").one()
    r = TestClient(app).get(f"/publications/{pj.id}/package", auth=("ceo", "test-pass"))
    assert r.status_code == 200
    z = zipfile.ZipFile(io.BytesIO(r.content))
    cover = Image.open(io.BytesIO(z.read("cover.jpg")))
    assert cover.size == (1080, 1920) and cover.format == "JPEG" and len(z.read("cover.jpg")) < 2_000_000
    caption = z.read("caption.txt").decode()
    tags = caption.split("\n\n")[1].split()
    assert len(tags) == 5 and "#shorts" not in tags and len(set(tags)) == 5


def test_calendar_speaks_plainly(session, cfg):
    """Owner's screenshot 2026-10-16: an off platform read as 'cancelled', stale 'dry run' tags after
    going live, and a video that failed QC missing from the calendar with no explanation."""
    from fastapi.testclient import TestClient

    from waitwhy.api.app import app
    from waitwhy.models import QualityReview
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")       # scheduled while dry-run is on
    fb = session.query(PublicationJob).filter_by(platform="facebook").one()
    fb.status, fb.last_error = "cancelled", f"facebook {pub.SWITCHED_OFF}"
    held = f.ready_video(session, cfg, approved=False, state="NEEDS_REVISION")
    session.add(QualityReview(video_version_id=held.current_version_id, reviewer="automated", passed=False,
                              score=80, checks=[], blocking_issues=["no_excessive_silence: silence 9.3-10.9 s"]))
    set_setting(session, "dry_run_mode", False)
    session.commit()
    html = TestClient(app).get("/calendar", auth=("ceo", "test-pass")).text
    assert "skipped: facebook is off" in html and "waiting for its slot" in html
    assert "dry run" not in html                                      # live now: no stale test-post tags
    assert "Not scheduled yet" in html and "no_excessive_silence" in html and held.title in html


def test_failed_post_has_a_retry_button_that_reposts(session, cfg):
    """Owner 2026-10-24: YouTube failed while signed out; after reconnecting there was no Retry on the post."""
    from fastapi.testclient import TestClient

    from waitwhy.api.app import app, csrf_token
    set_setting(session, "mock_publish_scenario", {"youtube": "ok"})
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    yt = session.query(PublicationJob).filter_by(platform="youtube").one()
    yt.status, yt.last_error, yt.error_class = "failed", "YouTube refresh token expired or revoked", "auth"
    session.commit()
    c = TestClient(app)
    assert f"/publications/{yt.id}/retry" in c.get(f"/videos/{v.id}", auth=("ceo", "test-pass")).text
    assert f"/publications/{yt.id}/retry" in c.get("/calendar", auth=("ceo", "test-pass")).text
    r = c.post(f"/publications/{yt.id}/retry", data={"csrf": csrf_token("ceo")}, auth=("ceo", "test-pass"),
               follow_redirects=False)
    assert r.status_code in (302, 303)
    session.expire_all()
    yt = session.get(PublicationJob, yt.id)
    assert yt.status == "scheduled" and yt.last_error is None
    _publish_all(session)
    assert session.get(PublicationJob, yt.id).status == "published"


def test_signed_out_failures_go_out_again_one_a_day_after_reconnect(session, cfg):
    """Nov-Dec 2026: the YouTube sign-in lapsed and ten posts failed with an auth error."""
    set_setting(session, "dry_run_mode", False)
    jobs = []
    for _ in range(3):
        v = f.ready_video(session, cfg)
        pub.schedule_video(session, get_config(session), v, "test")
        yt = session.query(PublicationJob).filter_by(video_id=v.id, platform="youtube").one()
        yt.status, yt.last_error, yt.error_class = "failed", "YouTube refresh token expired or revoked", "auth"
        jobs.append(yt)
    session.commit()
    c = get_config(session)
    assert pub.requeue_after_reconnect(session, c, check=lambda cfg, p: False) == []   # still signed out
    assert {j.status for j in jobs} == {"failed"}
    asked = []
    out = pub.requeue_after_reconnect(session, c, check=lambda cfg, p: asked.append(p) or True)
    assert len(out) == 3 and asked == ["youtube"]          # one sign-in check per platform
    times = sorted(j.scheduled_at for j in jobs)
    assert {j.status for j in jobs} == {"scheduled"}
    assert all((b - a).total_seconds() >= 20 * 3600 for a, b in zip(times, times[1:]))   # a day apart
    assert pub.requeue_after_reconnect(session, c, check=lambda cfg, p: True) == []   # nothing left


def test_other_failures_are_not_requeued(session, cfg):
    set_setting(session, "dry_run_mode", False)
    v = f.ready_video(session, cfg)
    pub.schedule_video(session, get_config(session), v, "test")
    yt = session.query(PublicationJob).filter_by(platform="youtube").one()
    yt.status, yt.last_error, yt.error_class = "failed", "video rejected", "permanent"
    session.commit()
    assert pub.requeue_after_reconnect(session, get_config(session), check=lambda cfg, p: True) == []


# ---------------------------------------------------------------- "did people stay" metrics (2026-12-08)
class _Resp:
    def __init__(self, status=200, body=None):
        self.status_code, self._body, self.text = status, body or {}, str(body or "")

    def json(self):
        return self._body


def _report(cols, rows):
    return _Resp(200, {"columnHeaders": [{"name": c} for c in cols], "rows": rows})


ALLOWED_YT = {"https://www.googleapis.com/youtube/v3/videos", "https://youtubeanalytics.googleapis.com/v2/reports"}
YT_COLS = ["views", "shares", "subscribersGained", "averageViewDuration", "averageViewPercentage", "engagedViews"]


def _youtube(monkeypatch, main=None, traffic=None, retention=None, stats=None):
    """A YouTubeAdapter whose HTTP calls are answered from these canned responses (or raise them)."""
    calls = []
    main = main if main is not None else _report(YT_COLS, [[1818, 7, 2, 9.4, 38.2, 842]])
    traffic = traffic if traffic is not None else _report(["insightTrafficSourceType", "views"],
                                                           [["SHORTS", 1703], ["YT_SEARCH", 74]])
    retention = retention if retention is not None else _report(
        ["elapsedVideoTimeRatio", "audienceWatchRatio", "relativeRetentionPerformance"],
        [[round(i / 100, 2), round(1.2 - i / 100, 4), 0.4 if 25 <= i <= 75 else 0.9] for i in range(1, 101)])

    def get(url, params=None, **kw):
        calls.append((url, dict(params or {})))
        if url.endswith("/youtube/v3/videos"):
            out = stats or _Resp(200, {"items": [{"statistics": {"viewCount": "1900", "likeCount": "40",
                                                                 "commentCount": "3"}}]})
        elif params.get("dimensions") == "insightTrafficSourceType":
            out = traffic
        elif params.get("dimensions") == "elapsedVideoTimeRatio":
            out = retention
        else:
            out = main(params) if callable(main) else main
        if isinstance(out, Exception):
            raise out
        return out

    monkeypatch.setattr(ad.httpx, "post", lambda *a, **k: _Resp(200, {"access_token": "t"}))
    monkeypatch.setattr(ad.httpx, "get", get)
    return ad.YouTubeAdapter("id", "secret", "refresh", "api"), calls


def test_youtube_metrics_include_who_stayed_traffic_and_retention(monkeypatch):
    yt, calls = _youtube(monkeypatch)
    m = yt.fetch_metrics("vid1")
    assert (m["views"], m["likes"], m["comments"]) == (1900, 40, 3)                 # live count, Data API
    assert (m["shares"], m["followers_gained"], m["avg_view_duration_s"], m["avg_pct_viewed"]) == (7, 2, 9.4, 38.2)
    assert (m["analytics_views"], m["engaged_views"], m["stayed_pct"]) == (1818, 842, 46.3)   # 842 / 1818
    assert m["traffic_sources"] == {"SHORTS": 1703, "YT_SEARCH": 74} and m["feed_views"] == 1703
    curve = m["retention_curve"]
    assert len(curve) == 20 and curve[0] == [0.01, 1.19, 0.9] and curve[-1][0] == 0.96   # every 5th of 100 points
    assert m["relative_retention_mid"] == 0.4                                       # mean over positions 0.25-0.75
    assert {u for u, _ in calls} == ALLOWED_YT                                      # only the audited endpoints
    assert all(p["ids"] == "channel==MINE" and p["filters"] == "video==vid1" for u, p in calls if "analytics" in u)


def test_youtube_extra_requests_fail_soft(monkeypatch):
    yt, _ = _youtube(monkeypatch, traffic=_Resp(403, {"error": "forbidden"}),
                     retention=ad.httpx.ConnectError("network down"))
    m = yt.fetch_metrics("vid1")
    assert m["views"] == 1900 and m["shares"] == 7 and m["stayed_pct"] == 46.3     # the rest still arrives
    for k in ("traffic_sources", "feed_views", "retention_curve", "relative_retention_mid"):
        assert k not in m                                                           # unavailable, never zero


def test_youtube_retention_with_zero_rows_is_left_out(monkeypatch):
    yt, _ = _youtube(monkeypatch, retention=_report(["elapsedVideoTimeRatio", "audienceWatchRatio",
                                                     "relativeRetentionPerformance"], []),
                     traffic=_report(["insightTrafficSourceType", "views"], [["YT_SEARCH", 3]]))
    m = yt.fetch_metrics("vid1")
    assert "retention_curve" not in m and "relative_retention_mid" not in m
    assert m["traffic_sources"] == {"YT_SEARCH": 3} and m["feed_views"] is None    # no Shorts-feed entry: not zero


def test_youtube_stayed_is_none_without_views_and_survives_a_refused_metric(monkeypatch):
    yt, _ = _youtube(monkeypatch, main=_report(YT_COLS, [[0, 0, 0, 0, 0, 0]]))
    m = yt.fetch_metrics("vid1")
    assert m["engaged_views"] == 0 and m["stayed_pct"] is None                      # 0 / 0 is not "0% stayed"
    # engagedViews refused: the request that has always worked is used instead
    old = lambda p: (_Resp(400, {"error": "unknown metric"}) if "engagedViews" in p["metrics"]   # noqa: E731
                     else _report(YT_COLS[:5], [[1818, 7, 2, 9.4, 38.2]]))
    yt, calls = _youtube(monkeypatch, main=old)
    m = yt.fetch_metrics("vid1")
    assert m["shares"] == 7 and m["avg_pct_viewed"] == 38.2 and "stayed_pct" not in m and "engaged_views" not in m
    # the whole Analytics API down: the live counts still come back
    down = _Resp(500, {})
    yt, _ = _youtube(monkeypatch, main=down, traffic=down, retention=down)
    assert yt.fetch_metrics("vid1") == {"views": 1900, "likes": 40, "comments": 3}


def _insights(**vals):
    return _Resp(200, {"data": [{"name": k, "values": [{"value": v}]} for k, v in vals.items()]})


def _instagram(monkeypatch, main=None, skip=None):
    calls = []
    main = main or _insights(views=900, reach=700, likes=30, comments=2, shares=4, saved=5,
                             ig_reels_avg_watch_time=6500, total_interactions=41,
                             ig_reels_video_view_total_time=5_850_000)
    skip = skip if skip is not None else _insights(reels_skip_rate=64.3)

    def get(url, params=None, **kw):
        calls.append(params["metric"])
        out = skip if params["metric"] == "reels_skip_rate" else (main(params) if callable(main) else main)
        if isinstance(out, Exception):
            raise out
        return out

    monkeypatch.setattr(ad.httpx, "get", get)
    return ad.InstagramAdapter("17", "tok", "graph.instagram.com", "v25.0"), calls


def test_instagram_metrics_include_skip_rate(monkeypatch):
    ig, calls = _instagram(monkeypatch)
    m = ig.fetch_metrics("m1")
    assert (m["views"], m["reach"], m["saves"], m["avg_view_duration_s"]) == (900, 700, 5, 6.5)
    assert m["skip_rate"] == 64.3 and m["stayed_pct"] == 35.7
    assert m["total_interactions"] == 41 and m["total_watch_time_s"] == 5850.0
    assert calls[-1] == "reels_skip_rate" and "reels_skip_rate" not in calls[0]     # asked for on its own
    for bad in ("follows", "profile_visits", "follow_type"):                        # these fail for our Reels
        assert not any(bad in c for c in calls)


def test_instagram_extra_requests_fail_soft(monkeypatch):
    for skip in (_Resp(400, {"error": {"message": "unsupported metric"}}), ad.httpx.ReadTimeout("slow"),
                 _insights(reels_skip_rate=None), _Resp(200, {"data": []})):
        ig, _ = _instagram(monkeypatch, skip=skip)
        m = ig.fetch_metrics("m1")
        assert m["views"] == 900 and m["total_interactions"] == 41
        assert "skip_rate" not in m and "stayed_pct" not in m                       # unavailable, never zero
    # the longer metric list refused: ask again for the list that has always worked
    old = lambda p: (_Resp(400, {"error": {"message": "bad metric"}})   # noqa: E731
                     if "total_interactions" in p["metric"]
                     else _insights(views=900, reach=700, likes=30, comments=2, shares=4, saved=5,
                                    ig_reels_avg_watch_time=6500))
    ig, calls = _instagram(monkeypatch, main=old)
    m = ig.fetch_metrics("m1")
    assert m["views"] == 900 and m["avg_view_duration_s"] == 6.5 and m["stayed_pct"] == 35.7
    assert "total_interactions" not in m and "total_watch_time_s" not in m and len(calls) == 3


# ---------------------------------------------------------------- "is disconnected" alert (2026-12-08)
def _fail_auth(session, platform="youtube"):
    """Schedule one more video and let its post to ``platform`` fail on sign-in."""
    v = f.ready_video(session, get_config(session))
    c = get_config(session)
    pub.schedule_video(session, c, v, "test")
    pj = session.query(PublicationJob).filter_by(video_id=v.id, platform=platform).one()
    with pytest.raises(AuthError):
        pub.publish(session, c, pj)
    return pj


def test_disconnected_alert_says_what_is_waiting_and_how_to_fix_it(session, cfg):
    from datetime import timedelta
    set_setting(session, "mock_publish_scenario", {"youtube": "fail_auth"})
    first = _fail_auth(session)
    n = session.query(Notification).filter_by(dedupe_key="auth:youtube").one()
    assert n.title == "YouTube is disconnected: 1 video waiting, none posted yet"
    assert n.severity == "high" and "sent" == n.status
    for line in ("cd ~/daily-shorts && .venv/bin/python scripts/youtube_auth.py ~/Downloads/client_secret_*.json",
                 "Sign in and pick the Why In Clay channel.", ".venv/bin/python scripts/check_youtube.py",
                 "1 video could not be posted and is waiting.", "No video has reached YouTube yet.",
                 "mock youtube: token expired"):
        assert line in n.body
    # a second video fails the same day: still ONE alert (same key), with the newer count in its body
    _fail_auth(session)
    n = session.query(Notification).filter_by(dedupe_key="auth:youtube").one()
    assert n.occurrences == 2 and "2 videos could not be posted and are waiting." in n.body
    assert n.title.startswith("YouTube is disconnected: 1 video")      # the count never becomes a new alert
    # next day (the first alert is older than the 24 h window): one fresh alert with the real numbers
    n.created_at = datetime.now(timezone.utc) - timedelta(hours=30)
    session.add(PlatformPost(publication_job_id=first.id, video_id=first.video_id, platform="youtube",
                             external_id="old", privacy_status="public", is_public=True, is_mock=True,
                             published_at=datetime.now(timezone.utc) - timedelta(days=12, hours=2)))
    session.commit()
    _fail_auth(session)
    titles = [x.title for x in session.query(Notification).filter_by(dedupe_key="auth:youtube")
              .order_by(Notification.created_at)]
    assert titles[-1] == "YouTube is disconnected: 3 videos waiting, nothing posted for 12 days" and len(titles) == 2
    newest = session.query(Notification).filter_by(title=titles[-1]).one()
    assert "The last video reached YouTube 12 days ago" in newest.body
    assert "more are scheduled and will fail too" not in newest.body   # every post in this test already failed


def test_instagram_disconnected_alert_has_its_own_fix(session, cfg):
    set_setting(session, "mock_publish_scenario", {"instagram": "fail_auth"})
    _fail_auth(session, "instagram")
    n = session.query(Notification).filter_by(dedupe_key="auth:instagram").one()
    assert n.title == "Instagram is disconnected: 1 video waiting, none posted yet"
    assert "scripts/check_instagram.py" in n.body and "INSTAGRAM_ACCESS_TOKEN" in n.body
    assert "youtube_auth.py" not in n.body
    assert "scheduled and will fail too" not in n.body                  # nothing else is queued for Instagram
    pub.schedule_video(session, get_config(session), f.ready_video(session, cfg), "test")
    _, body = pub.disconnected_alert(session, "instagram", "x")
    assert "1 video could not be posted and is waiting. 1 more video is scheduled and will fail too." in body


def test_dead_publish_job_does_not_push_a_second_alert_for_the_same_outage(session, cfg):
    """Nov 2026: every failed post sent "integration disconnected" AND "Job publish failed permanently"."""
    set_setting(session, "mock_publish_scenario", {"youtube": "fail_auth", "instagram": "ok", "facebook": "ok",
                                                   "tiktok": "manual"})
    for _ in range(2):
        v = f.ready_video(session, cfg)
        pub.schedule_video(session, get_config(session), v, "test")
    session.commit()
    _publish_all(session)
    assert session.query(WorkflowJob).filter_by(type="publish", status="dead").count() == 2
    pushed = session.query(Notification).filter(Notification.severity == "high",
                                                Notification.category != "manual_action").all()
    assert [n.dedupe_key for n in pushed] == ["auth:youtube"] and pushed[0].occurrences == 2
    quiet = session.query(Notification).filter(Notification.category == "job.publish").all()
    assert len(quiet) == 2 and {(n.severity, n.status, n.is_incident) for n in quiet} == {("low", "batched", False)}
    assert all(n.title == "A video could not be posted: YouTube is disconnected" for n in quiet)


# --- the missed-post check (coo.publish_due) and never uploading the same video twice ---------------
def _scheduled(session, minutes_ago, *, queued=False, status="scheduled", attempts=0):
    """One YouTube post due ``minutes_ago`` minutes ago, with or without a live queue entry."""
    from datetime import timedelta
    set_setting(session, "platforms", {p: {"enabled": p == "youtube"} for p in ("youtube", "instagram", "facebook", "tiktok")})
    v = f.ready_video(session, get_config(session))
    pub.schedule_video(session, get_config(session), v, "test", at=datetime.now(timezone.utc) - timedelta(minutes=minutes_ago))
    pj = session.query(PublicationJob).filter_by(video_id=v.id).one()
    pj.status, pj.attempts = status, attempts
    if not queued:
        for j in session.query(WorkflowJob).filter_by(type="publish", video_id=v.id):
            j.status = "dead"
    session.commit()
    return pj


def _live_publish_jobs(session):
    return session.query(WorkflowJob).filter(WorkflowJob.type == "publish", WorkflowJob.status == "queued").all()


def _missed_alerts(session):
    return [n for n in session.query(Notification).all() if "Missed publishing window" in n.title]


def test_missed_post_without_a_queue_entry_is_queued_once(session, cfg):
    from waitwhy.agents import coo
    pj = _scheduled(session, 45)
    assert coo.publish_due(session, get_config(session))["missed_requeued"] == ["youtube"]
    session.commit()
    assert [j.payload["publication_job_id"] for j in _live_publish_jobs(session)] == [str(pj.id)]
    assert len(_missed_alerts(session)) == 1
    assert coo.publish_due(session, get_config(session))["missed_requeued"] == []   # five minutes later
    session.commit()
    assert len(_live_publish_jobs(session)) == 1 and len(_missed_alerts(session)) == 1
    _publish_all(session)
    assert session.get(PublicationJob, pj.id).status == "published"


@pytest.mark.parametrize("kw", [
    dict(minutes_ago=45, queued=True), dict(minutes_ago=10), dict(minutes_ago=-60),
    dict(minutes_ago=45, status="published"), dict(minutes_ago=45, status="blocked"),
    dict(minutes_ago=45, status="cancelled")])
def test_posts_that_are_not_missed_are_left_alone(session, cfg, kw):
    from waitwhy.agents import coo
    pj = _scheduled(session, **kw)
    before = len(_live_publish_jobs(session))
    assert coo.publish_due(session, get_config(session))["missed_requeued"] == []
    session.commit()
    assert len(_live_publish_jobs(session)) == before and not _missed_alerts(session)
    assert session.get(PublicationJob, pj.id).status == kw.get("status", "scheduled")


def test_missed_post_that_keeps_failing_is_given_up_not_retried_for_ever(session, cfg):
    from waitwhy.agents import coo
    pj = _scheduled(session, 300, attempts=coo.MAX_PUBLISH_ATTEMPTS)
    pj.last_error = "youtube-init 503"
    session.commit()
    assert coo.publish_due(session, get_config(session))["missed_requeued"] == []
    session.commit()
    pj = session.get(PublicationJob, pj.id)
    assert pj.status == "failed" and "503" in pj.last_error and not _live_publish_jobs(session)
    assert any("Gave up posting" in n.title for n in session.query(Notification).all())
    assert pub.retry_publication(session, pj, "user:test") is True   # the owner's Retry still works


class _Http:
    """Stands in for httpx in the adapters: answers by URL and counts the calls that publish something."""
    HTTPError = ad.httpx.HTTPError
    Response = ad.httpx.Response

    def __init__(self, **answers):
        self.answers, self.published = answers, 0

    @staticmethod
    def r(code, body=None, headers=None):
        return ad.httpx.Response(code, json=body or {}, headers=headers)

    def _answer(self, name):
        a = self.answers[name]
        if isinstance(a, Exception):
            raise a
        return a

    def post(self, url, **kw):
        if "oauth2" in url:
            return self.r(200, {"access_token": "t"})
        if "upload/youtube" in url:
            return self.r(200, {}, {"Location": "https://upload.example/session"})
        if url.endswith("/media"):
            return self.r(200, {"id": "container"})
        self.published += 1
        return self._answer("publish")

    def put(self, url, **kw):
        self.published += 1
        return self._answer("upload")

    def get(self, url, **kw):
        if "graph" in url:
            return self.r(200, {"status_code": "FINISHED"})
        return self._answer("status")


def _run_live(session, monkeypatch, tmp_path, platform, http):
    """Publish one post through the real adapter with a fake network, then let everything retry."""
    from waitwhy.agents import coo
    adapter = (ad.YouTubeAdapter("id", "secret", "refresh", "api") if platform == "youtube"
               else ad.InstagramAdapter("uid", "token", "graph.example", "v1"))
    monkeypatch.setattr(ad, "httpx", http)
    monkeypatch.setattr(ad.time, "sleep", lambda s: None)
    monkeypatch.setattr(pub, "adapter_for", lambda *a: adapter)
    monkeypatch.setattr(pub, "public_video_url", lambda *a: "https://cdn.example/v.mp4")
    pj = _scheduled(session, 45, queued=True)
    pj.platform = platform
    set_setting(session, "platforms", {platform: {"enabled": True}})
    for _ in range(3):
        _publish_all(session)
        coo.publish_due(session, get_config(session))
        session.commit()
    _publish_all(session)
    return session.get(PublicationJob, pj.id)


@pytest.mark.parametrize("status", [_Http.r(503), _Http.r(401), _Http.r(403, {"error": "quota"}),
                                    ad.httpx.ReadTimeout("no reply")])
def test_youtube_video_that_is_up_is_never_uploaded_again(session, cfg, monkeypatch, tmp_path, status):
    """The upload worked but reading its status back did not: keep the video id, don't upload again."""
    http = _Http(upload=_Http.r(200, {"id": "vid1"}), status=status)
    pj = _run_live(session, monkeypatch, tmp_path, "youtube", http)
    assert http.published == 1
    assert pj.status == "private_uploaded" and "did not confirm" in pj.last_error
    assert session.query(PlatformPost).one().external_id == "vid1"


@pytest.mark.parametrize("platform,name", [("youtube", "upload"), ("instagram", "publish")])
@pytest.mark.parametrize("answer", [_Http.r(503), ad.httpx.ReadTimeout("no reply")])
def test_unclear_answer_to_the_publish_call_waits_for_a_human(session, cfg, monkeypatch, tmp_path, platform, name, answer):
    http = _Http(**{name: answer})
    pj = _run_live(session, monkeypatch, tmp_path, platform, http)
    assert http.published == 1
    assert pj.status == "blocked"
    assert any(f"Verify {platform} upload" in n.title for n in session.query(Notification).all())


def test_a_clear_refusal_before_anything_is_uploaded_is_still_retried(session, cfg, monkeypatch, tmp_path):
    http = _Http(upload=_Http.r(200, {"id": "vid1"}),
                 status=_Http.r(200, {"items": [{"status": {"uploadStatus": "processed", "privacyStatus": "public"}}]}))
    real, fails = http.post, [2]

    def post(url, **kw):
        if "upload/youtube" in url and fails[0]:
            fails[0] -= 1
            return _Http.r(503)
        return real(url, **kw)
    http.post = post
    pj = _run_live(session, monkeypatch, tmp_path, "youtube", http)
    assert pj.status == "published" and http.published == 1
