from fastapi.testclient import TestClient

from tests import factories as f
from waitwhy.api.app import app, csrf_token
from waitwhy.models import AnalyticsSnapshot, Approval, PlatformPost, PublicationJob, SystemSetting, Video

client = TestClient(app)
AUTH = ("ceo", "test-pass")


def test_requires_auth():
    assert client.get("/").status_code == 401
    assert client.get("/healthz").json()["db"] is True


def test_all_pages_render(session, cfg):
    v = f.ready_video(session, cfg)
    session.commit()
    for path in ["/", "/pipeline", "/approvals", "/calendar", "/library", "/analytics", "/finance", "/sponsors",
                 "/agents", "/incidents", "/settings", f"/videos/{v.id}", "/api/status"]:
        r = client.get(path, auth=AUTH)
        assert r.status_code == 200, path


def test_pause_all_publishing_requires_csrf(session):
    assert client.post("/controls/publishing_paused/on", data={"csrf": "nope"}, auth=AUTH).status_code == 403
    r = client.post("/controls/publishing_paused/on", data={"csrf": csrf_token("ceo")}, auth=AUTH, follow_redirects=False)
    assert r.status_code == 303
    session.expire_all()
    assert session.get(SystemSetting, "publishing_paused").value is True


def test_protected_setting_needs_explicit_authorization(session):
    tok = csrf_token("ceo")
    r = client.post("/settings", data={"key": "monthly_hard_cap_usd", "value": "900", "csrf": tok}, auth=AUTH)
    assert r.status_code == 400
    r = client.post("/settings", data={"key": "monthly_hard_cap_usd", "value": "900", "csrf": tok,
                                       "confirm": "I AUTHORIZE monthly_hard_cap_usd"}, auth=AUTH, follow_redirects=False)
    assert r.status_code == 303
    session.expire_all()
    assert session.get(SystemSetting, "monthly_hard_cap_usd").value == 900
    assert session.query(Approval).filter_by(kind="setting_change").count() == 1


def test_owner_approves_from_dashboard(session, cfg):
    v = f.ready_video(session, cfg, approved=False, state="READY_FOR_REVIEW")
    a = Approval(video_id=v.id, kind="publication", status="pending")
    session.add(a)
    session.commit()
    r = client.post(f"/approvals/{a.id}/decide", data={"decision": "approved", "csrf": csrf_token("ceo")}, auth=AUTH,
                    follow_redirects=False)
    assert r.status_code == 303
    session.expire_all()
    assert session.get(Video, v.id).state == "APPROVED"


def _public_post(session, cfg, platform, days_ago, raw, **cols):
    from datetime import datetime, timedelta, timezone
    v = f.ready_video(session, cfg)
    v.title = f"Why {platform} {days_ago}"
    pj = PublicationJob(video_id=v.id, video_version_id=v.current_version_id, platform=platform,
                        idempotency_key=f"pub:{v.id}:{platform}", status="published", dry_run=False)
    session.add(pj)
    session.flush()
    p = PlatformPost(publication_job_id=pj.id, video_id=v.id, platform=platform, external_id=str(v.id),
                     privacy_status="public", is_public=True,
                     published_at=datetime.now(timezone.utc) - timedelta(days=days_ago))
    session.add(p)
    session.flush()
    session.add(AnalyticsSnapshot(platform_post_id=p.id, hours_since_publish=days_ago * 24 - 1, raw=raw, **cols))
    return v


def _cells(html, title):
    """The scorecard row for one video, as the text of its cells."""
    import re
    table = html.split('id="stayed"')[1].split("</table>")[0]
    row = next(r for r in table.split("<tr>") if title in r)
    return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", td)).strip()
            for td in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]


def test_analytics_scorecard_shows_who_stayed_against_the_targets(session, cfg):
    _public_post(session, cfg, "youtube", 9, {"views": 500}, views=500, shares=0)        # an old-style reading
    _public_post(session, cfg, "youtube", 3, {"stayed_pct": 46.3, "feed_views": 1703, "engaged_views": 842},
                 views=1818, shares=7, followers_gained=2, avg_pct_viewed=38.2)
    _public_post(session, cfg, "instagram", 1, {"skip_rate": 25.0, "stayed_pct": 75.0}, views=900, shares=4,
                 avg_view_duration_s=14.0)
    session.commit()
    html = client.get("/analytics", auth=AUTH).text
    assert "Did people stay?" in html
    intro = html.split('id="stayed"')[1].split("</p>")[0]
    assert "kept watching instead of swiping away" in intro
    assert "at least 60% on YouTube" in intro and "at least 70% on Instagram (no more than 30% skipping)" in intro
    assert "1 new follower per 1,000 views" in intro
    table = html.split('id="stayed"')[1].split("</table>")[0]
    assert table.index("Why instagram 1") < table.index("Why youtube 3") < table.index("Why youtube 9")   # newest first
    yt = _cells(html, "Why youtube 3")
    assert yt[1:] == ["1,818", "46.3% ✗ below 60%", "38%", "7", "2 ✓ on target", "1,703"]
    ig = _cells(html, "Why instagram 1")
    assert ig[1:] == ["900", "75% ✓ on target", "25%", "4", "—", "—"]       # 14 s of a 56 s video
    old = _cells(html, "Why youtube 9")
    assert old[1:] == ["500", "—", "—", "0", "—", "—"]       # not collected: a dash; a real 0 stays 0


def test_analytics_scorecard_without_posts_or_targets(session, cfg):
    from tests.conftest import set_setting
    assert "No posts yet." in client.get("/analytics", auth=AUTH).text.split('id="stayed"')[1].split("</table>")[0]
    set_setting(session, "pilot_targets", {"youtube_stayed_pct_min": None, "instagram_skip_rate_max": None,
                                           "follows_per_1000_views_min": None})
    _public_post(session, cfg, "youtube", 2, {"stayed_pct": 46.3}, views=1818, followers_gained=0)
    session.commit()
    r = client.get("/analytics", auth=AUTH)
    assert r.status_code == 200 and "Targets:" not in r.text
    assert _cells(r.text, "Why youtube 2")[1:] == ["1,818", "46.3%", "—", "—", "0", "—"]   # no marks
