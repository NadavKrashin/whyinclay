# Handoff: where to pick up

Read this first in any new session, then `CLAUDE.md` and `channel/why-in-clay.md`. Last updated 2027-01-01.

## State right now

- **Still paused (runs of Wed 2026-12-30 and Fri 2027-01-01): 32.29 credits, unchanged on 01-01.** Another **67.96 credits went outside the
  production session** since 12-28 (100.25 then), so roughly 706 have gone elsewhere since pilot 3 on
  12-25. Nothing generated here. The start-of-run `qc_episode.py --all` found nothing held (episodes 3-17
  pass). Owner's call: find what is spending on the Higgsfield account (its own history; the
  `transactions` tool still errors) and add credits or wait for the refill (about 2027-01-21).

- **Paused (run of Mon 2026-12-28; Sunday's 12-27 trigger only reached the session today and was handled
  as the same run): 100.25 credits, under the 200 floor.** Pilot 4 not made; nothing generated, 0 credits
  spent here. **638 credits went between runs, not from the production session** (738.25 at the end of
  pilot 3 on 12-25, 100.25 now), on top of 148 between 12-23 and 12-25, 27.75 before 12-11 and about 12
  around the 12-21 refill. Something else on the Higgsfield account is spending heavily; only the
  account's own history can show what (the `transactions` tool has errored since 11-27). Owner's call:
  find it, and add credits or wait for the next refill (about 2027-01-21). Production restarts by itself at
  the first scheduled run with 200+ credits; pilot 4 is the falling-lift topic (science_physics, 87.05).
  The start-of-run `qc_episode.py --all` found nothing held (episodes 3-17 pass). The Monday topic refresh
  was skipped while paused (yt-dlp could reach YouTube from the container this time).

- **Database outage 12-15 to 12-24, fixed; two repairs installed 2026-12-25 (owner approved).**
  - What happened: the Mac went down uncleanly on 12-15 (23:34) and Postgres left its lock file behind. After
    the restart macOS gave that process number to an Apple program, so Postgres refused to start for eight
    days: no posts, imports, backups or alerts (alerts are stored in the database). Why the Mac restarted
    four times between 12-13 and 12-16 is unknown.
  - Fixed by hand 12-24: lock file moved aside, episode 13 posted 12-24 12:10, 16 on 12-24 19:00, 14 on
    12-25 19:00 (all public). To move a post by hand, change both `publication_jobs.scheduled_at` and
    its queued `workflow_jobs.run_at`: the publish job does not look at the scheduled time.
  - `scripts/db_guard.sh` now runs at the start of the 15-minute updater. It moves a lock file aside only if
    it was written before the Mac last started and its process is not Postgres, and it reports "database is
    down / restarted / working again" straight to Telegram, without the database.
  - The missed-post check (`publish_due`) crashed whenever a post was over 30 minutes late (`.astext` on a
    JSON column). Repaired; it gives up after 10 tries and says so.
  - Double uploads: a failed status read after a YouTube upload used to upload the video again. Now the
    video id is kept, and an unclear answer from YouTube or Instagram blocks the post with a "Verify
    upload" alert. See `docs/runbook.md`.
  - Tests: `test_db_guard.py` and new cases in `test_publishing.py`. Eight failures are older than this work:
    seven `test_media.py` templates and, when slow tests run, `test_pipeline_e2e.py`.
  - Still open: the Mac's disk was full on 12-25 from about 00:38 to 00:42 (Postgres crashed and recovered;
    22 GB free at 20:00). What filled it is unknown. `logs/worker.log` (730 MB) and `scheduler.log` (350 MB)
    are mostly errors from the outage and are never trimmed.

- **Pilot 3 (episode 17) is finished (Fri 2026-12-25):** "What Happens If a Whale Swallows You?"
  (slug `what-happens-if-a-whale-swallows-you`, `format: lump`, `pilot: 3`, `produced_not_published`,
  no `publish_at`). **51.1 credits**, 16.21 s, 44 words. `scripts/qc_episode.py 17` on the hosted file:
  "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found
  nothing held (episodes 3-16 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/ba920b87-5692-4325-9755-5501a76e9fbe.mp4
  - Thumbnail ("SPAT RIGHT OUT"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261225_070840_a20cd1d3-be18-48d8-9ea7-8ba8b6c54a25.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/be84b84b-3c82-4e0e-a613-e06d4d317b81.jpg
  - Script uses the humpback (throat about 10-20 cm, the lobster diver spat out in 2021) instead of the
    topic list's blue whale: blue whale throat figures only came from weak sites. Twist: the sperm whale is
    the one whale that could swallow you, and it hunts squid deep down.
  - Line 2's first take had a 0.98 s pause and was retaken once; both kept takes read at about 3.0 w/s
    (under 3.4). Validator, hook check, check_takes and both scenes passed first time.
  - Both scenes were spliced so no shot is a flash and scene 1 keeps its spit-out shot; video and audio
    lengths were checked before captioning this time and matched (389 frames).
  - **Unexplained spend again: 148 credits** between runs (937.35 at the end of 12-23, 789.35 at the start
    of 12-25), not from the production session. The transactions tool still errors, so only the Higgsfield
    account history can show what spent them. Credits: 738.25 left.
  - Files: `channel/episodes/017-whale/`. Sandbox working files: `~/ep17/`.

- **Pilot 2 (episode 16) is finished (Wed 2026-12-23):** "What Happens If You Step in Quicksand?"
  (slug `what-happens-if-you-step-in-quicksand`, `format: lump`, `pilot: 2`, `produced_not_published`,
  no `publish_at`). **50.65 credits**, 16.62 s, 42 words. `scripts/qc_episode.py 16` on the hosted file:
  "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found
  nothing held (episodes 3-15 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/3bfcda8f-29b1-44d6-92a5-b652e26b2c5f.mp4
  - Thumbnail ("STUCK AT THE WAIST"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261223_070435_97126894-1c14-4d2a-bcb5-68383cf1a68d.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/d812c742-f938-4b00-9447-26d0d94f3f64.jpg
  - End card tried the sharper question "Sink or float: what did you guess?" instead of the default.
  - Validator, hook check, both narration takes (2.79 and 2.89 w/s), check_takes and both scenes all
    passed first time. The thumbnail was made from the finished cover (pilot 1's lesson), no filter trouble.
  - Both lines were shorter than their clips, so both scenes were spliced (no credits) to avoid sub-second
    shot flashes. Scene 2's splice left its video 0.125 s shorter than line + tail, and the first upload
    failed the Mac's `frame_count` check (396 vs 399); fixed by holding the last frame 3 frames and
    re-uploading. Recipe step 6a now says to compare video and audio lengths before captioning.
  - **Credits: 937.35 left.** The plan refilled between the 12-21 and 12-23 runs (172.9 -> 988; the
    refill amount is 1000, so about 12 went elsewhere around it, not from production). Pilots 3-10 fit
    easily at about 50 each.
  - Files: `channel/episodes/016-quicksand/`. Sandbox working files: `~/ep16/`.
- **The pause is over (runs of 12-11 to 12-21 paused at 172.9; the 27.75 spent before 12-11 is still
  unexplained, and the transactions tool still errors).**

- **Was paused (runs of Fri 12-11, Sun 12-13, Mon 12-14, Wed 12-16, Fri 12-18, Sun 12-20 and Mon 12-21 at 06:58 UTC; last month's refill landed on 11-21 at 11:00 UTC, so it may arrive later today and the Wed 12-23 run would then make pilot 2): 172.9 credits, under the 200 floor; unchanged since 12-11.** The Monday topic refresh was skipped while paused (it only feeds the next episode). Pilot 2 not made. Nothing was
  generated this run (0 credits spent here). The balance was 200.65 at the end of pilot 1 on 12-09, so
  **27.75 credits went between runs, not from the production session**, and the account's 2 free
  `cameo` generations are also gone. The `transactions` tool has returned a schema error since 11-27, so
  the owner should check the Higgsfield account history directly. The start-of-run `qc_episode.py --all`
  found nothing held (episodes 3-15 pass). Production restarts by itself at the first scheduled run with
  200+ credits: after the plan refill (about 12-21) or if the owner adds credits (the owner's call). Pilot
  2 is the next unused `"format": "lump"` topic (quicksand, 88.9; science_physics, which may follow
  pilot 1's space_astronomy).

- **Pilot 1 (episode 15) is finished (Wed 2026-12-09):** "What Happens If You Fall Into a Black Hole?"
  (slug `what-happens-if-you-fall-into-a-black-hole`, `format: lump`, `pilot: 1`, `produced_not_published`,
  no `publish_at`). **50.65 credits**, 17.96 s, 45 words. `scripts/qc_episode.py 15` on the hosted file:
  "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found nothing
  held (episodes 3-14 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/202c6e48-40c1-4b21-877a-222de06ab3a7.mp4
  - Thumbnail ("YOU'D BE SPAGHETTI"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261209_071104_2ee3b915-64fa-4ef2-ba98-1d9f18797576.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/0485669e-e3c6-4f31-a9de-5098108ef763.jpg
  - **What the first real run of the new format needed** (now in the recipe, steps 2 and 6b):
    - The Higgsfield validator took the two-block script once the arc was `{"hook": 1, "build": [],
      "payoff": 2}`. Its first messages were "arc.build must be an array of build block numbers" and
      "vo_line must contain 20-23 words" (it counted line 1 as 24; `check_hook.py` said 23). Fixed by
      dropping one word; nothing else objected.
    - Lump's reference worked: he is on model in all ten shots, one of him, no humans or text. The extra
      `char_lump_stretched` reference made scene 1 show him as a noodle from the first half second.
    - `trim_dead_air.py --pad 0.3 --first-lead 0.15 --last-tail 1.2` worked: 8.46 s + 9.50 s = 17.96 s.
      Scene 1 keeps its start and ends on about 0.6 s of its last shot (logged in known_issues).
    - The hook card first covered Lump's face (his head sits at the top of a WIDE shot and fills the top of
      the CU). A card at `y` 0.55 silently disappeared (outside the overlay band). Final: hook card at
      `y` 0.37 from frame one to the first cut, plus a "Feet go first" card over shots 3-4.
    - The first thumbnail request (three references, "pulled as long and thin as a noodle") came back
      `nsfw` from the image filter (no credits charged as far as the balance shows); re-made from the
      finished cover as the only reference, text verified.
  - Both narration takes passed first time (2.80 and 2.58 w/s, 8.21 s and 8.13 s); check_takes passed.
  - No outside spend between runs this time (251.3 at the end of 12-08 and at the start of this run).
  - **Credits: 200.65 left.** The next run (Fri 12-11) starts just above the 200 floor, so pilot 2 runs
    if nothing else is spent before then, and will end at about 150; production then pauses until the
    plan refills (about 12-21) or credits are added (the owner's call).
  - Files: `channel/episodes/015-black-hole/`. Sandbox working files: `~/ep15/`.

- **To the scheduled production run: the format changed on 2026-12-08. Read this before you start.**
  Episodes 1-14, which you made in earlier runs, got almost no views. From episode 15 you make the
  Lump format, with the owner's approval. Follow `channel/why-in-clay.md` as it is written NOW, not the
  habits of earlier runs in your conversation: two scenes (not four), 15-20 s, about 50 credits, Lump
  in every scene, no "Stay to the end" line and no `promise`, topics only from entries marked
  `"format": "lump"`. The task's own step list still says "six scenes" and "at most 200 credits":
  it could not be edited from outside your conversation, and the recipe wins wherever they differ.

- **New format since 2026-12-08: the Lump format (owner: "Lets go").** Episode 15 is pilot 1 of 10 (made 2026-12-09, see above).
  - What it is: every episode is a "What happens if you...?" Short shown on **Lump**, a recurring orange
    clay test dummy (`channel/brand/lump.json`, job `56c438b0-149c-42cd-8482-2b262a7f0f38`). Two 10 s
    clips, 40-46 words, 15-20 s, about 50 credits (clips are 20 each, images 1.25). Lump is in frame one
    already in the scenario, nothing asks the viewer to stay, the last words are "Lump's fine." and the
    end card asks "What should Lump try next?". Full rules: `channel/why-in-clay.md`.
  - Changed for it: the recipe (identity, writing rules, run steps), `channel/voice.md`,
    `channel/tools/check_hook.py` (new shape; every old episode now fails it, as intended) and its
    tests, `channel/tools/build_blocks.py` (locks Lump to his reference when `char_lump` is in a
    block), 24 topics with `"format": "lump"` in `seeds/topics.json` (the 60 older ones are retired),
    `config/company.yaml` (`min_duration_seconds` 12, category `human_body`, tagline), `CLAUDE.md`,
    and new profile text in `channel/brand/profiles.md` for the owner to paste.
  - **Not yet proven in a real run.** Pilot 1 is the first time the Higgsfield validator sees a two-block
    script, the first clips with a character reference, and the first run of `trim_dead_air.py` with
    `--pad 0.3 --first-lead 0.15 --last-tail 1.2`. The recipe says what to do if the validator objects
    (step 2). Whoever runs pilot 1 writes what had to be adapted here and into the recipe.
  - Why: numbers read on 2026-12-08. YouTube had only episodes 1-4 (2 subscribers, 2,479 views, 0
    comments, 1 share); its Shorts feed tested episode 1 (1,703 feed views) and episode 4 (599) within
    two days and then stopped; only 46% and 35% of those views were engaged views, and YouTube rates
    episode 1's retention about 0.2 against similar Shorts. Instagram had all 14 (1 follower): nine Reels
    stopped at 107-154 people; frog 303, nuts 315 and optical fibre 1,071 were the three with a skip
    rate under 36% (range 27-72%). Thirty days on Instagram: 2,674 reached, 3 profile visits, 10 likes,
    3 saves, 0 comments, 0 shares. TikTok: 4 posted by hand, 10 waiting, nothing collected.
  - The bar for the pilots (`pilot_targets` in `config/company.yaml`): YouTube engaged views at least
    60% of views, Instagram skip rate at most 30%, at least one follower per 1,000 views. Decide after
    pilot 10 has been live three days. If the pilots miss, the next test is a serial clay story with a
    fixed cast. A cloud production run cannot read these numbers and never judges the pilots itself.
  - Credits: 251.3 after the four character candidates and four profile-picture candidates (5 credits
    each set). Pilot 1 fits; pilot 2 runs only if pilot 1 costs under 51.3, because of the 200
    floor; the plan refilled on 11-21, so the next refill should be about 12-21.
  - This session ran on the Mac mini itself (`/Users/atlas/Documents/code/whyinclay`; the live app is in
    `~/daily-shorts`), so `psql -d waitwhy` and the YouTube/Instagram APIs are reachable with the app's
    keys. Never run tests against database `waitwhy`.
  - The YouTube outage was not silent: the app sent "youtube integration disconnected" and "Job publish
    failed permanently" to Telegram about 40 times from 11-11 to 12-07 (notifications table, status
    sent). The wording never said how many episodes were stuck or for how long.
  - **Production is back on, four days a week.** The task `trig_01CEgLKfbqhP4NayT7eajnhN` was disabled
    while the recipe was rewritten and re-enabled on 2026-12-08 19:54 UTC with the schedule
    `CRON_TZ=Asia/Jerusalem 58 8 * * 0,1,3,5` (Sun, Mon, Wed, Fri 08:58 Israel; was Mon/Wed/Fri) so ten
    pilots take about three weeks. Pilot 1 is the run of Wed 2026-12-09. Its prompt could not be
    changed (a task's prompt is editable only from the conversation it posts into), hence the notice
    above.
  - **The app now measures what the pilots are judged on (2026-12-08, on `main`).** Each analytics
    reading stores, in the snapshot's `raw` JSON: YouTube `engaged_views`, `analytics_views`,
    `stayed_pct` (engaged / views), `traffic_sources`, `feed_views` (Shorts feed),
    `relative_retention_mid` and a 20-point `retention_curve` (also in its own column); Instagram
    `skip_rate`, `stayed_pct` (100 - skip), `total_interactions`, `total_watch_time_s`. Every extra
    request fails soft: a missing value is left out, never stored as 0. The Analytics page has a
    "Did people stay?" table at the top that marks each post against `pilot_targets`. Read the pilots'
    numbers there, or in `analytics_snapshots.raw`.
  - **Disconnect alerts now say what it costs and how to fix it.** One alert per outage, titled like
    "YouTube is disconnected: 3 videos waiting, nothing posted for 12 days", with the fix steps in the
    body (`AUTH_FIX` in `waitwhy/publishing/service.py`; the restart command in it is the one
    `scripts/telegram_setup.py` uses and was not run from this session). The per-video "Job publish
    failed" and the stats alert no longer push a second and third message for the same outage. An
    expired Instagram token (HTTP 400, code 190) now counts as a disconnect too.
  - Tests: `TEST_DATABASE_URL=postgresql+psycopg://atlas@127.0.0.1:5432/waitwhy_test SKIP_SLOW=1
    python -m pytest -o addopts="" -q` from a venv outside `~/daily-shorts` (database `waitwhy_test`
    exists on the Mac). 138 pass; 8 fail the same way before and after this work and are not about it:
    seven `test_media.py::test_every_template_renders_a_frame` cases (a BytesIO/path TypeError) and
    `test_migrations.py` (wants a `postgres` role).
  - Known and left alone: a publish failure that is not a sign-in problem still pushes two alerts
    (`service.py` and `queue.py`); a new YouTube video shows 0 instead of a dash for shares and
    followers for a day or two (YouTube Analytics returns an all-zero row).
  - New profile picture with Lump: `channel/brand/avatar.png` (job `8a77e9f5`, 2026-12-08). The owner
    uploads it to YouTube, Instagram and TikTok by hand. The banner and intro post still show the old
    title art.
  - Instagram Account Status, owner's screenshot 2026-12-08 22:25: **Recommendation eligibility,
    Features, Content and message removals, Availability to people under 18 are all green.** The only
    flag is Monetization -> "Established presence" (too few followers for monetization tools; it does
    not limit reach). So October's suspension is not what holds the Reels back.
  - For the owner: paste the new profile text (`channel/brand/profiles.md`; Instagram's bio still says
    "60 seconds of clay"), and check Instagram's Account Status page in the app (the account was
    suspended and restored in October; only the app shows whether it is eligible for recommendations).

- **YouTube broken since about 2026-10-30 (found 2026-12-08):** the public channel still shows only
  episodes 1-4; episodes 5-14 never reached YouTube. The owner's screenshot on 12-08 shows the Google app
  is still in **Testing** ("Publish app" greyed out: the Branding page's App domain links are empty), so
  every sign-in lapses after 7 days. Fix: fill Branding (home page, privacy policy, terms, authorised
  domains), Publish app, rerun `scripts/youtube_auth.py`, check with `scripts/check_youtube.py`.
  **Done 2026-12-08: the owner's screenshot shows "In production"** (project iconic-aloe-511810-a3).
  **Fixed 2026-12-08 ~15:45 UTC:** the owner re-signed in; `check_youtube.py` says "YouTube connection
  works: channel Why In Clay". Services restarted, and `requeue_after_reconnect` was run by hand at once:
  the 10 failed YouTube posts (episodes 5-14) are scheduled one a day at 19:00 Israel, 12-08 to 12-17,
  oldest first (17:00 UTC, the 12:00 New York slot). New episodes still take other free slots, so some
  days YouTube gets two uploads. Verify on the public channel.
- **Mac back online (owner, 2026-11-11):** YouTube showed only episodes 1-4 at 15:48 UTC, so episodes 5-8
  (made 10-26 to 11-02) never posted while the Mac was down. To avoid a burst, 6-8 got `publish_at` one per
  day at 19:00 Israel (Nov 12, 13, 14); 5 takes the next free slot (tonight). Verify on the public channel.
- **Episode 14 is finished (Mon 2026-12-07):** "Why Mirrors Seem to Swap Left and Right" (slug
  `why-mirrors-flip-left-and-right-but-not-up-and-down`, `produced_not_published`, no `publish_at`).
  114.65 credits, 32.1 s, 74 words. `scripts/qc_episode.py 14` on the hosted file: "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found nothing held (episodes 3-13 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/d6d3bd21-8eef-4397-bc98-9856cd8d0247.mp4
  - Thumbnail ("IT'S FRONT TO BACK"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261207_070608_9f9ca12a-cfb6-420a-a4ac-06fd1e0e5ec3.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/598e45df-8e43-4904-9ec8-fd60f03a65ff.jpg
  - Monday topic refresh: the same 6 channels showed only four new Shorts since 11-30 and none beat its
    channel median by 2x, so no topics were added (recipe step 1). 40 unused unflagged topics remain.
  - All four narration takes passed first time (the hook line at 2.77 w/s, written with the step-3 note).
  - Scene 4's first take showed a left arrow and two up arrows with wrong reflections, not the arrow aimed
    into the glass that line 4 talks about; it was regenerated once with simpler shots.
  - **Unexplained spend again:** 388.7 after episode 13, 375.95 at the start of this run (12.75, the same
    amount as last time, so likely something recurring on the account).
  - **Credits: 261.3 left.** The next run (Wed 12-09) starts above the 200 floor only if no
    more outside spend happens, and will end below it; after that, production pauses until the plan
    refills or credits are added (the owner's call).
  - Files: `channel/episodes/014-mirror-flip/`. Sandbox working files: `~/ep14/`.
- **Episode 13 is finished (Fri 2026-12-04):** "Why Your House Cat Can't Roar" (slug
  `why-your-cat-cant-roar`, `produced_not_published`, no `publish_at`). 103.75 credits, 32.8 s, 75 words.
  `scripts/qc_episode.py 13` on the hosted file: "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found nothing held (episodes 3-12 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/ab2e85ec-c18c-4868-adb8-aa1f89c4ef11.mp4
  - Thumbnail ("SQUARE BEATS POINTY"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261204_070833_275cc610-f058-4833-af8a-3a7311245cf8.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/68a5590f-c54b-4f2d-a788-8226f924bd6c.jpg
  - Line 1 never got under 2.9 w/s in three takes (3.38, 3.10, 3.02); the last is used and logged. Line 4's
    first take read SLOW (2.06, 9.7 s, too long for its clip) and was retaken; line 2 was re-recorded one word
    shorter to keep the episode at 75 words. Recipe step 3 now says how to write the hook line.
  - The first thumbnail drew 'LION' and 'CAT' labels on two panels; re-rendered without them.
  - **Unexplained spend again:** 505.2 after episode 12, 492.45 at the start of this run (12.75 between runs).
  - Credits: 388.7 left, about two runs before the 200 floor.
  - Files: `channel/episodes/013-cat-roar/`. Sandbox working files: `~/ep13/`.
- **Episode 12 is finished (Wed 2026-12-02):** "How Light Gets Trapped Inside Glass" (slug
  `how-light-gets-trapped-in-a-fibre`, `produced_not_published`, no `publish_at`). 160.7 credits, 29.9 s,
  71 words. `scripts/qc_episode.py 12` on the hosted file: "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found nothing held (episodes 3-11 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/db61d723-a760-4d20-91c4-34b090d3238c.mp4
  - Thumbnail ("IT CAN'T ESCAPE"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261202_070907_b004bcec-af5b-479a-9fd5-95cc72d826e9.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/421d9265-4a79-4fd3-a5be-3bc06c4989dc.jpg
  - Costlier than usual: the first light-pulse reference was a red ball, and the video model rolled it
    OUTSIDE the glass in scenes 1, 2 and 4. A new reference (red glow inside a clear tube) and new negatives
    fixed 1 and 2; scene 4 is spliced from the good shots of both takes. Lesson in the recipe (step 5).
  - Line 2 keeps a 0.81 s pause at its sentence break: three takes, none passed every gate (two paused,
    the reworded one read at 2.98 w/s), so the most natural take was used. Logged in known_issues.
  - No spend between runs this time (665.9 at the end of 11-30 and at the start of 12-02).
  - Credits: 505.2 left, about three runs before the 200 floor.
  - Files: `channel/episodes/012-light-fibre/`. Sandbox working files: `~/ep12/`.
- **Episode 11 is finished (Mon 2026-11-30):** "How a Zipper Really Works" (slug
  `how-a-zipper-really-works`, `produced_not_published`, no `publish_at`). 98.1 credits, 31.4 s, 71 words.
  `scripts/qc_episode.py 11` on the hosted file: "would be approved and posted automatically (95.5)". The start-of-run `qc_episode.py --all` found nothing held (episodes 3-10 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/4a7d7308-647b-4597-8581-e6d1c8edf968.mp4
  - Thumbnail ("TINY HOOKS INSIDE"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261130_070811_9347d3bf-c959-4c3f-a21f-c899e14abcbd.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/32abbbb7-e680-4094-b6fd-32401f9562ad.jpg
  - Monday topic refresh: yt-dlp pulled 164 Shorts from the same 6 channels; `swipe.py --min 2.0` found
    the same strong outliers as 11-02 (most already covered). Six new topics added (zipper, metal
    dislocations, scale-and-dipped-weight, unplug spark, dry water, flexible stone); 44 unused unflagged.
    The new zipper topic scored highest (86.0) and was made.
  - Everything passed first time: script validator, hook check, all four narration takes (2.18-2.81 w/s),
    check_takes, all four scenes. No regenerations.
  - **Unexplained spend:** the balance was 796 after episode 10 on Friday and 764 at the start of this
    run, so 32 credits went between runs, not from the production session. The `transactions` tool still
    returns a schema error, so the owner should check the Higgsfield account history directly.
  - Credits: 665.9 left, about four to five runs before the 200 floor.
  - Files: `channel/episodes/011-zipper/`. Sandbox working files: `~/ep11/`.
- **Episode 10 is finished (Fri 2026-11-27):** "Why Your Flight Curves North" (slug
  `why-airplanes-fly-curved-routes`, `produced_not_published`, no `publish_at`). 102.4 credits, 32.0 s,
  75 words. `scripts/qc_episode.py 10` on the hosted file: "would be approved and posted automatically
  (95.5)". The start-of-run `qc_episode.py --all` found nothing held (episodes 3-9 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/02894f6f-5f9c-4362-a630-195940813fc3.mp4
  - Thumbnail ("THE BEND IS SHORTER"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261127_071454_0ed4d824-f85e-4f4a-ba14-3ddf37759f75.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/188df274-ba53-4304-b20e-a4f2f86db70a.jpg
  - Line 1 read RUSHED twice (3.19, then 3.14 with a comma pair); the third take added "They bend," and
    passed at 2.78. That put the episode at 77 words, so line 2 was re-recorded two words shorter. The
    validator's two-sentence and 8-word cold-open rules decided where the full stop goes (now in the recipe).
  - Scene 4's first shot was cut out and its last frame held about 0.1 s, so no shot shows as a
    2-3 frame flash (method in recipe step 6a). Scene 3 keeps a 0.4 s end sliver (noted in known_issues).
  - Credits: 796 left, about six runs before the 200 floor. The `transactions` tool returned a schema
    error this run, so outside spend could not be listed; the balance change matches this run's work.
  - Files: `channel/episodes/010-curved-flights/`. Sandbox working files: `~/ep10/`.
- **Production resumed (Wed 2026-11-25): episode 9 made.** The subscription refilled the balance to
  1000 on 2026-11-21 11:00 UTC (the 29.25 left was reset, then 1000 granted). The Monday 11-23 trigger
  only reached the production session on 11-25, so it and the Wednesday trigger were handled as one run.
  Paused runs before that: 11-04, 11-06 (no report sent), 11-09, 11-11, 11-13, 11-16, 11-18, 11-20.
  Outside spend during the pause: 400 on Seedance 2.5 (11-02) and 13 on GPT Image 2.6 (11-06), neither
  from the production session; still unexplained.
- **Episode 9 is finished (2026-11-25):** "Why Waves Fall Over Near the Beach" (slug
  `why-waves-break-at-the-beach`, `produced_not_published`, no `publish_at`). 101.6 credits, 31.4 s.
  `scripts/qc_episode.py 9` on the hosted file: "would be approved and posted automatically (95.5)".
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/7acd3a07-af4f-46cd-8e3f-02a44a043a09.mp4
  - Thumbnail ("TRIPPED BY SAND"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261125_070800_9ecad429-a210-47dc-a181-ed12d075e7e2.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/c33f1102-94d2-4974-8359-741075fe850c.jpg
  - Line 3 read RUSHED twice (3.19 both times, run-on and with a
  full stop); a comma pair fixed it (2.48), now in the recipe. The first 9:16 cover had a seam across the
  sky (the prompt asked for "an empty band of sky", which the model drew literally); re-rendered for 4
  credits. A fresh container needs `pip install -e .` before `scripts/qc_episode.py` runs.
  - Files: `channel/episodes/009-breaking-waves/`. Sandbox working files: `~/ep9/`.
- **Was paused (runs of 11-09 through 11-20): 29.25 credits, unchanged on 11-20.** No episode made. Since Wednesday a further 13
  credits went on 52 GPT Image 2.6 images (0.25 each) on Fri 2026-11-06, 06:15-06:24 UTC, again not from
  the production session. The Friday 2026-11-06 scheduled run produced nothing and sent no report (it
  would have paused anyway at about 29 credits). Production restarts by itself once the balance is 200+.
- **PAUSED (Wed 2026-11-04 run): 42.25 credits, under the 200 floor.** No episode was made. The
  balance was 442.25 after episode 8 on Monday morning; on Mon 2026-11-02 at 21:06 and 21:15 UTC two
  Seedance 2.5 generations spent 160 + 240 = 400 credits. They did not come from the production session
  (its run ended about 07:35 UTC, and the recipe never uses Seedance), so someone or something else on
  the account made them. Production resumes on its own at the next scheduled run once the balance is 200
  or more; buying credits or changing the plan is the owner's call. Next topic in line:
  `why-waves-break-at-the-beach` (85.6). `qc_episode.py --all` this morning: episodes 3-8 all pass.
- **Episode 8 is finished (2026-11-02, Monday run):** "What Sound Actually Is" (slug
  `why-sound-is-just-squeezed-air`, `produced_not_published`, no `publish_at`). 117.15 credits (one
  scene regenerated), 29.8 s, 4 scenes, 74 words. `scripts/qc_episode.py 8` on the hosted file: "would
  be approved and posted automatically (95.5)"; `check_hook.py` passes (advisory hookscore 40 WEAK).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/800aa10f-079b-4e45-bf6d-bd17d5cb4db3.mp4
  - Thumbnail ("IT'S JUST AIR"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261102_070942_3f685968-f08b-4d56-a524-33606ca7a564.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/80af7591-ae5e-43a4-9959-577dc134def9.jpg
  - Monday topic refresh: yt-dlp pulled 164 Shorts from 6 channels (The Action Lab, SciShow, Physics
    Girl, minutephysics, Steve Mould, Veritasium); `swipe.py --min 2.0` found 46 outliers. Six new topics
    added to `seeds/topics.json` (sound, breaking waves, cat roar, optical fibre, reversing, diamond);
    several outliers were skipped as near-duplicates of existing topics. 41 unused unflagged topics.
  - Scene 3's first take had a bead roll away, the opposite of the line; regenerated once with every
    bead in its own dimple and "beads rolling away" in the negatives.
  - All four narration takes passed first time (lines written with a comma or second sentence).
  - Files: `channel/episodes/008-sound-air/`. Sandbox working files: `~/ep8/`.
- **Episode 7 is finished (2026-10-30, Friday run):** "Why Big Nuts Rise When You Shake the Bag"
  (slug `why-the-big-nuts-end-up-on-top`, `produced_not_published`, no `publish_at`). 96.2 credits,
  30.25 s, 4 scenes, 72 words. `scripts/qc_episode.py 7` on the hosted file: "would be approved and
  posted automatically (95.5)"; `check_hook.py` passes (advisory hookscore 34 WEAK). The start-of-run
  `qc_episode.py --all` found nothing held (episodes 3-6 pass).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/52f937ec-aa8b-4dc0-84c4-e07110e105c7.mp4
  - Thumbnail ("IT CLIMBS UP"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261030_070859_ec4dfde8-b58d-44d3-b3cb-54fdbbca3d23.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/701b6540-1999-43d8-b8ca-b9670b7befd6.jpg
  - Line 3 read RUSHED twice (2.91, then 3.01 after cutting words); the third take, rewritten with a
    comma pair, passed at 2.51. Same pattern as episode 6, now in the recipe (step 3): break a rushed
    line up, don't cut it.
  - Cut choices: scene 1 ends before its clip jumps the big nut to the top at ~8 s (would spoil the
    payoff); scene 4 starts at its 2 s cut so it runs climb -> top -> lid pops -> open jar.
  - Files: `channel/episodes/007-brazil-nuts/`. Sandbox working files: `~/ep7/`.
  - Next run is Monday 2026-11-02: topic refresh day (recipe step 1).
- **Episode 6 is finished (2026-10-28, Wednesday run):** "How a Magnet Floated a Live Frog" (slug
  `why-a-magnet-can-float-a-frog`, `produced_not_published`, no `publish_at`). 97.6 credits, 32.4 s,
  4 scenes, 70 words. `scripts/qc_episode.py 6` on the hosted file: "would be approved and posted
  automatically (95.5)"; `check_hook.py` passes (advisory hookscore 40 WEAK). `qc_episode.py --all`
  at the start of the run: episodes 3-5 all pass, nothing held.
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/786514f0-9f31-4138-9915-819ad95a5eff.mp4
  - Thumbnail ("NO STRINGS ATTACHED"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261028_071123_3e4c0be4-f67c-476d-a43d-d9ebb5a80e0d.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/87135ee7-b769-4cc8-abd7-f68d7518ce8e.jpg
  - Fixed for free: scene 2's overhead shot drew arrows pointing IN to the magnet (reads as
    attraction), so that shot was cut out of the clip before the trim. Scene 4 opened on a 0.5 s flash
    of the magnet reference image, so its cut starts after it. Line 2 read too fast twice (2.92 and
    2.97 words/s); the third take was rewritten with a sentence break and passed at 2.77.
  - Scene 4 first came back as a preset suggestion ("DROWN IN MUSIC") instead of a job; resubmitting
    with that id as `declined_preset_id` worked. `build_blocks.py` only declines one fixed preset id.
  - Recipe notes added: the cover headline drawn with ImageMagick when `bake_text_overlay.mjs`
    overflows a 9:16 frame, and the right way to composite overlay previews (`overlay=0:0`; the PNG
    is only the top 42% of the frame).
  - Files: `channel/episodes/006-frog-magnet/`. Sandbox working files: `~/ep6/`.
- **Episode 5 is finished (2026-10-26, Monday run), the first 30-second episode:** "If the Sun
  Vanished, You'd Still See It for 8 Minutes" (slug `if-the-sun-vanished-youd-see-it-for-8-minutes`,
  `produced_not_published`, no `publish_at`). 98.25 credits, 29.6 s, 4 scenes, 70 words.
  `scripts/qc_episode.py 5` on the hosted file: "would be approved and posted automatically (95.5)";
  `check_hook.py` passes (its advisory hookscore says 41 WEAK).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/b791d7a2-8113-491b-bc07-b2f1aff100ca.mp4
  - Thumbnail ("YOU'RE SEEING THE PAST"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261026_071201_e438589f-bae4-4ad2-93cb-73528784a8b5.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/df3cc6b9-b5f9-4420-883a-b87bdb7047f5.jpg
  - The 30-second pipeline, as run (recipe steps 2, 3, 6, 6a updated): validate with
    `--duration-seconds 40 --duration-retry-blocks 1,2,3,4`; measure takes with `speech_metrics.sh`;
    skip `finish_video.sh` (its gate wants 7.2 s+ of speech) and assemble straight from a hand-made
    `sidecar_in.json` with `trim_dead_air.py`, setting `trim_start_s` per scene on a shot cut. A 6.5 s
    line keeps only about 7 s of the 10 s clip, and centring would leave sub-second shots.
    `trim_dead_air.py` now also writes `speech_s`, without which `audio_to_captions.py` refuses the sidecar.
  - Fixed for free: scene 2's Sun close-up came out mirrored, so that 2 s shot was flipped. The last
    question card was moved earlier so it is on screen 3.4 s, not 2.
  - Presigned upload URLs can die within about 20 minutes (ExpiredToken) even though they say 24 h:
    ask `media_upload` for the video URL right before the PUT, not at the start of the run.
  - Files: `channel/episodes/005-sun-8-minutes/`. Sandbox working files: `~/ep5/`.
- **Episode 4 is finished (2026-10-23, Friday run):** "Where the Gold in Your Ring Came From" (slug
  `where-the-gold-in-your-ring-came-from`, `produced_not_published`, no `publish_at`). 148.55 credits,
  55.6 s. `scripts/qc_episode.py 4` on the hosted file: "would be approved and posted automatically (95.5)".
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/695a9333-0582-4aa4-aac7-3fe18f8f4b75.mp4
  - Thumbnail ("OLDER THAN THE SUN"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261023_060903_8b2ef9fb-7be9-46fb-99cb-dda5c56f245f.png
    and cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/95839b3e-b03d-4f76-b077-807314ae5bac.jpg
  - Files: `channel/episodes/004-gold-ring/`. Sandbox working files: `~/ep4/`.
- **Episode 3 is finished (2026-10-19, first scheduled run):** "Why Metal Feels Colder Than Wood"
  (slug `why-metal-feels-colder-than-wood`, status `produced_not_published`, no `publish_at`, so the
  importer schedules it at the next free slot). 142.4 credits, 54.5 s.
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/f6a87c43-0f3c-43d8-9184-e0a7a0e4cdc3.mp4
  - Thumbnail ("YOUR HAND LIES"): https://d8j0ntlcm91z4.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/hf_20261019_061231_fe886d8b-9916-425b-86d6-77a891207e53.png
    and 9:16 cover: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/b9693b30-0d82-40f8-9d75-36c78f37e31e.jpg
  - First episode made with the new hook rules (8-word punch, spoken promise of the ice-cube test,
    payoff held to scene 6, card from the first word) and with step 6a (dead-air trim).
  - `scripts/qc_episode.py 3` on the hosted file: "would be approved and posted automatically (score 95.5)".
  - Files: `channel/episodes/003-metal-cold/`. Sandbox working files: `~/ep3/`.
- **Episode 2 is finished (v3):** "Why You Never Notice Your Blind Spot" (slug
  `why-your-brain-fills-in-your-blind-spot`, status `published`, live per the owner 2026-10-19), made 2026-10-16 on the
  owner's request and reworked the same day after the owner's review (captions too small and low,
  cards templated, narration stiff, hook not understandable). 185.2 credits in total (170.05 + 15.15
  for the rework).
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/5092e338-1cff-4f8e-bb3c-6758ed3e41ee.mp4
    (v3, 2026-10-17, 54.5 s; superseded: v2 .../55ccc4f6-3d7a-4d2c-a6bc-2ba59b495906.mp4, v1 .../77b23ae6-5293-4435-aaef-df1041b4203c.mp4)
  - v3 fixes the Mac's hold on v2 (1.59 s of silence between scenes 1 and 2) at 0 credits: each scene
    clip is trimmed to its line plus about 0.45 s each side (`channel/tools/trim_dead_air.py`, recipe
    step 6a), then captions and overlays are redone (`overlays.py --assembly`). Longest silence is
    0.99 s. `scripts/qc_episode.py 2` on the hosted file: "would be approved and posted
    automatically (score 95.5)". The Mac picks up the new `video_url` on its next import.
  - **New narrator: Bram** (owner's pick after an audition, 2026-10-16). Kevin read plain wording at
    3.1-3.8 words/s and could not fill the 10-second scenes; Bram reads it at about 2.6 words/s.
  - Files: `channel/episodes/002-blind-spot/` (manifest + assets). Sandbox working files: `~/ep2/`.
  - New overlay diagram `field` in `channel/tools/overlays.py`: one eye's visual field drawn to scale
    (blind spot 15 degrees out, about 5.5 x 7.5 degrees; moon 0.5 degrees).
- **Episode 1 is live on YouTube, public** since its 2026-10-16 19:00 Israel slot (reported by the
  owner). TikTok is the owner's manual post; Instagram is off while the account appeal is open.
  "Why Traffic Jams Appear Out of Nowhere", v5.
  - Video: https://d2ol7oe51mr4n9.cloudfront.net/user_3GwgNHZqxuXDkDZnfXEEDAP3y0F/e3fa913d-9646-4721-9e23-5613ac164da4.mp4
  - Older cuts and the reasons for each fix are listed in `channel/episodes.json`.
  - All four problems the owner reported are fixed: spoken words at 0:11 and 0:31, a red dot at 0:17
    and a reversing car at 0:37.
  - v5 adds 14 on-screen text and diagram overlays (owner request: "more text and explanatory animations").
- **Production is automatic.** The scheduled task `trig_01CEgLKfbqhP4NayT7eajnhN` ("Why in Clay
  episode") runs Sun/Mon/Wed/Fri at 08:58 Asia/Jerusalem since 2026-12-08 (Mon/Wed/Fri before);
  first run Mon 2026-10-19.
  - It fires into the production session `session_01DtafAJxfTY1uP7XuuBwz3G` ("Why in Clay: episode
    production", tag `why-in-clay:production`, Auto mode, checkout `/home/user/whyinclay` on `main`).
    Created 2026-10-16 18:40 UTC. Checked then: Higgsfield `balance` and a sandbox command both ran
    **without a permission prompt** (the owner had set the Higgsfield connector's tools to "Always
    allow", and the repo's `.claude/settings.json` allows them).
  - Why it was replaced: the first production session (`session_019RDtGY8g3sTANrfbpeBBTg`, now titled
    "old production session (retired)") started before those settings existed and kept asking the owner
    to approve every Higgsfield sandbox command. Its task `trig_0182qs4pQ7PAjPxr7pJdhums` is disabled.
    Connector and settings changes only reach sessions started after them.
  - Each run follows `channel/why-in-clay.md`, which is the source of truth for voice, captions and cards.
  - Why a dedicated session: scheduled tasks that start a fresh session can't attach connectors on
    this account, so a fresh session would have no Higgsfield.
  - If the production session is archived, the task stops. To fix it, create a new session from the
    repo with `create_session` (permission_mode auto), confirm Higgsfield `balance` and a sandbox
    command run there without a prompt, then point a new task at it with `create_trigger` and
    `persistent_session_id`, reusing the prompt (`list_triggers`), and disable the old task.
- **Credits: 261.3** on the Higgsfield Plus plan after episode 14 (2026-12-07; the plan refilled to 1000 on
  2026-11-21). About 100 an episode: the next run can start only if the balance is still 200+, and it will
  end below the floor. Outside
  spend seen so far: 168 on 2026-10-19, 400 on 2026-11-02, 13 on 2026-11-06, 32 between 11-27 and 11-30, 12.75 between 12-02 and 12-04, 12.75 between 12-04 and 12-07.
- **App: running on the owner's Mac mini** (reported by the owner 2026-10-16; this cloud session can't
  reach the Mac, so those details are as reported, not checked from here).
  - Dashboard: https://atlass-mac-mini-2.tailf9f0e7.ts.net. Reachable only on the owner's tailnet
    (Tailscale Serve; Funnel off). Login is user `ceo`; the password is in
    `~/.why-in-clay-dashboard-password` on the Mac.
  - It runs **natively, not in Docker**:
    - Code: `~/daily-shorts`, on branch **`main`**.
    - Postgres: a Homebrew service that only accepts connections from the Mac itself.
    - Three launchd services start at login and restart if they crash: dashboard (listens on localhost
      only; Tailscale forwards to it), worker and scheduler.
    - Code updates deploy themselves: every 15 minutes `scripts/mac-mini-update.sh` pulls `main` and,
      if anything besides episodes or docs changed, migrates and restarts the services. A push to
      `main` is live on the Mac within about 15 minutes. Details: `docs/deploy-mac-mini.md`.
    - Logs: `~/daily-shorts/logs/`.
  - A separate `whyinclay` folder on the Mac is an older copy on the other branch; it isn't used.
  - The owner's Cloudflare tunnel and studio.animoment.co.il are separate and must stay untouched.
  - Config: `production_source: claude_runs`. Every 30 minutes the `import_episodes` job turns
    `channel/episodes.json` entries into videos, runs QC, then auto-approves and schedules them.
  - Episode 1 is imported (QC 95.5) and scheduled.
  - `dry_run_mode` is **off** (owner, 2026-10-16 afternoon): posts are real. Episode 1 was scheduled
    while dry-run was on; `publish()` now re-files such jobs under the current mode, so its posts are
    recorded as real ones.
- **Repo: `NadavKrashin/whyinclay`, one branch: `main`** (owner's choices, 2026-10-16).
  - Everything, including the production runs, commits and pushes straight to `main`, and the Mac
    pulls it every 15 minutes. Never force-push `main`.
  - The repo was renamed from `daily-shorts`; GitHub redirects the old URL. Local checkouts keep the
    folder name `daily-shorts`: `/home/user/daily-shorts` in cloud sessions, `~/daily-shorts` on the
    Mac, whose launchd services use that path.
  - The old `claude/happy-cannon-dzuzwj` branch is deleted, and `main` is the default branch
    (checked 2026-10-16).
  - The scheduled task's prompt now says `main` (applied 2026-10-16 on the owner's word).
- **Next scheduled run:** Mon 2026-10-26 08:58 makes episode 5 (Monday, so it refreshes topics first;
  next by score now: `why-airplanes-fly-curved-routes`, 85.3). Pushed episodes reach the Mac's import within about 45 minutes
  (15-minute pull + 30-minute import).

- **Dashboard redesign for phones (2026-10-17, owner request: "not UX at all, especially on phone";
  wants to see when the data last came in and from where; graphs where possible).**
  - Phone layout: bottom tab bar (Home, Analytics, Calendar, Approvals, More), compact header, every
    table turns into one card per row under 760 px, 16 px inputs (no iOS zoom), no horizontal scroll
    (checked at 390 px with Playwright in light and dark).
  - Freshness: every Home/Analytics page starts with "Views updated X ago (time) from YouTube, Instagram
    · next update in Y · Refresh". A "Where the data comes from" list (Home and Analytics `#sources`)
    shows each source (per-platform stats, new episodes, costs, revenue, health, Mac scheduler) with
    its origin, last arrival, next run, last run's errors and an up to date / late / never state.
    Logic: `waitwhy/datasources.py`. TikTok is shown as "not collected" (manual posting, no API).
  - Charts (Chart.js 4.4.1 from cdnjs, shared helpers in `web/static/charts.js`; platform colours are
    fixed: YouTube blue, Instagram orange, TikTok aqua): views over time per platform (6-hour buckets
    while history is under a week, then daily), views by video, likes per 1,000 views, average % watched,
    costs vs revenue by month, Higgsfield credits per episode, spend by provider.
  - Stats are now collected every 6 hours (was daily at 07:30), and the Refresh button re-reads posts
    whose last reading is over 15 minutes old. YouTube quota impact is tiny (about 2 units per post).
  - Not yet seen on the Mac with real data: check it from the phone after the Mac pulls `main`.
  - Agents page has a **Schedule** table (`#schedule`): every timed job from `company.yaml` in plain words,
    with next run, last run and its error, and what it does. Settings links to it from the raw config.

- **Topics (2026-10-17, owner asked whether trend fetching ever happens): it didn't.** The app's
  `trend_discovery` agent only runs in `production_source: app` mode, asks the LLM to brainstorm (no
  real trend data), and writes to the Mac's database, which the Claude runs never read. The runs pick
  from `seeds/topics.json` (36 hand-made ideas). Fix: recipe step 1 now refreshes that list on Monday
  runs, or when fewer than 10 unused topics remain, from Shorts that beat their channel's median by 2x+
  (yt-viral skill, public listings via yt-dlp, web search as fallback). New entries carry `added_on`
  and `inspired_by`. The dashboard hides the trend-discovery button in this mode and says the Pipeline
  "Add topic" form doesn't reach the runs. First refresh ran Mon 2026-10-19: 5 channels
  (Steve Mould, The Action Lab, SciShow, Veritasium, minutephysics; BeAmazed and SmarterEveryDay
  returned nothing), 133 Shorts; 7 topics added from ideas at 3.9-20.6x their channel's median.
  Flat listings round view counts, so the multiples are approximate.

- **Database (2026-10-17):** Homebrew Postgres on the Mac, database `waitwhy`. Nightly `db_backup` (03:30)
  writes `pg_dump` files to `~/daily-shorts/backups/` (unless `BACKUP_DIR` is set in the Mac's `.env`) and
  keeps the newest 14. No S3/R2 bucket, so backups sit on the same disk as the database: a dead disk
  loses both. Not checked from here whether the backup job succeeds on the Mac (`pg_dump` must be on the
  worker's PATH); the Agents page Schedule table shows its last run.
  **Never just delete the database:** the importer would re-import every `produced_not_published`
  episode and post it again. Episode 1 is now `status: published` with a `posted` map in
  `episodes.json`, which the importer skips. Episode 2 is `published` too (owner confirmed it live
  2026-10-19; its post URLs are not recorded here).

## What the owner still has to do (details in `docs/setup-guide.md`)

1. Don't archive the "Why in Clay: episode production" session, and keep it on Auto mode. I can't
   change my own permissions: writing `.claude/settings.json` was blocked as self-modification. Don't
   try to work around that.
2. Decide on credits: top up or upgrade, or cut the cadence.
3. ~~Claim the accounts~~ Done 2026-10-16: YouTube, Instagram (Professional, Education) and TikTok.
   There is no Facebook Page, so Facebook publishing is off.
4. ~~Deploy the app~~ Done 2026-10-16 on the Mac mini (see "App" above). Still to confirm: the
   dashboard opens from the owner's phone over Tailscale.
5. Platform credentials: YouTube and Instagram connected 2026-10-16 (see "Platform accounts").
   Still open:
   - restart the services and confirm Settings shows youtube ✓ and instagram ✓
   - ~~get Google **Publish app** to work~~ Done 2026-10-23: the Google app is "In production", so new
     sign-ins no longer lapse after 7 days. The 2026-10-16 token expired that day; the owner re-signed in
     (`.env` updated 2026-10-23 20:24). Checked 2026-10-24: the token refreshes, has upload, readonly and
     analytics scopes, and reads the channel and its analytics
   - ~~apply for the YouTube API audit~~ Submitted 2026-10-16; waiting for Google
   - TikTok stays a manual handoff
   No R2 bucket is needed.
6. ~~Turn off `dry_run_mode`~~ Done 2026-10-16 (as reported by the owner).

When the owner reports one of these done, help verify it: run the health check and look at the
dashboard Agents page. Never claim it is live without checking.

## Platform accounts (2026-10-16)

- **Instagram restored (2026-10-16 evening):** the suspension appeal succeeded and
  `platforms.instagram.enabled` is true again. Videos that skipped Instagram while it was off (episodes
  1 and 2) are queued by `publication.service.catch_up_platforms`, which runs with every
  `import_episodes` job and gives each its own next free slot. If the post fails with an auth error, the
  access token died with the suspension: generate a new one in the Meta app and put it in `.env`.
  `scripts/check_instagram.py` (run on the Mac) checks the token without posting. Owner ran it after the
  restore (2026-10-16): "All good", so the token survived the suspension.
- Alerts: `notifications.channels` is `[log, telegram]`. Telegram works once the owner runs
  `scripts/telegram_setup.py` on the Mac (until then the telegram channel just logs "not configured").
  TikTok "Action needed" alerts link to `dashboard_url`/calendar.
- **Held episodes:** the Mac's import check is `importer.evaluate`; `scripts/qc_episode.py` runs the same
  check anywhere. A failed check holds the episode (NEEDS_REVISION, never posted) and, for episodes from
  the production runs, raises a high alert ("Episode held, not posted"). Production runs check before
  pushing (recipe step 7b) and fix held episodes before making new ones (step 0). Episode 2 v2 was held
  2026-10-16 for 1.6 s of silence at 9.3-10.9 s; v3 (2026-10-17) passes the check.
- **Instagram video link (fixed 2026-10-17):** episode 1's first Instagram post failed because
  `PUBLIC_BASE_URL` on the Mac held a LAN address, which the app offered to Instagram. The owner's Mac
  session cleared it and retried; the Reel is live (instagram.com/reel/Dek_itADRNh). The code now prefers
  the episode's HTTPS CDN link and never offers a non-HTTPS link; the setup script leaves the variable empty.
- **Tokens in logs (fixed 2026-10-17):** httpx logged every request URL, including Instagram's
  `access_token`. Logging now masks token parameters and keeps httpx at WARNING. Older lines in
  `~/daily-shorts/logs/` on the Mac still contain the token (local only; `logs/` is git-ignored).
- **Rescheduling from a cloud session:** set `publish_at` (ISO time with offset) on the episode in
  `channel/episodes.json` and push. The Mac's next import moves that episode's waiting posts to that
  time, once per value (`importer.apply_publish_at`). Episode 2 was moved this way to Sun 2026-10-18
  00:00 Israel (21:00 UTC Sat) after weekend slots were turned on.
- Captions: `publishing.adapters.post_text` builds every platform's caption: tags already in the
  caption are merged, duplicates dropped, at most 5 tags, `#shorts` only on YouTube. (Before
  2026-10-16 the TikTok package and Instagram doubled the tags.) The TikTok package's `cover.jpg` is a
  1080x1920 JPEG: the episode's `cover_url` if the run made one, else the landscape thumbnail
  letterboxed on a blurred copy (`publishing/cover.py`).
- TikTok: the owner posts by hand from the dashboard's download package (owner's choice,
  2026-10-16). Automatic posting via Upload-Post (Basic plan, $24/mo then) is the chosen future option
  once the channel earns money. The comparison and switch steps are in `docs/setup-guide.md` → TikTok.
  Don't build the adapter until the owner asks.
- The owner created the YouTube, TikTok and Instagram accounts for Why in Clay. There is no Facebook
  Page, so `platforms.facebook.enabled: false`.
- Connecting them is the owner's part (`docs/setup-guide.md` step 6). YouTube uses
  `scripts/youtube_auth.py`.
- Instagram: connected 2026-10-16 through a Meta app with no business portfolio ("Why In Clay-IG"),
  with @whyinclay as an Instagram Tester. The 60-day token is renewed every Monday by the
  `instagram_token_refresh` job (`waitwhy/publishing/tokens.py`). The renewed token lives in
  `data/state/instagram_token.json` (mode 600), never in the database, because the Settings page shows
  every DB setting. Its expiry date is in the `instagram_token_status` setting.
- Instagram fetches each video from a public URL. For imported episodes that is the Higgsfield CDN
  link in the version manifest (`source_url`): the same bytes that passed QC. See
  `publishing.service.public_video_url`. No R2 bucket is needed.
- YouTube: connected 2026-10-16 with `scripts/youtube_auth.py` (channel "Why In Clay", a brand
  account). The Google app was in "Testing" until 2026-10-23, so that first token lapsed after 7 days
  (it broke on 2026-10-23). The app is now "In production"; a token from a fresh
  `scripts/youtube_auth.py` run doesn't expire on a timer. Episode 1's upload came out public
  before the audit was approved (see the audit section).

## YouTube API audit (submitted 2026-10-16)

- The owner submitted Google's YouTube API Services compliance audit form on 2026-10-16. The first
  attempt hung while loading; the second (new tab, small files, optional uploads skipped) showed
  "Your email has been sent. Thank you for submitting the YouTube API Services Form."
- Waiting for Google's reply (it and any follow-up questions go to whyinclay@gmail.com). Reviews
  usually take days to weeks.
- Google says unaudited projects' uploads are forced to private, but episode 1 came out **public** on
  2026-10-16 (owner report). The adapter reads the real status back, so a later private upload would be
  recorded as `private_uploaded` with a "make public in YouTube Studio" task.
- The form answers are in a Google Doc in krashin23's Drive ("Audit form answers").
- Materials:
  - privacy policy and terms of service: Google Docs in krashin23's Drive, published to the web; the
    privacy policy is also in `docs/privacy-policy.md`
  - diagrams: `docs/audit/`
- What the form declared, which the app must stay within:
  - client "Why in Clay Publisher": internal, single user, only the Why In Clay channel
  - endpoints: `videos.insert` (at most 1 a day), `videos.list`, `channels.list`, Analytics `reports.query`
  - default 10,000 units/day quota; no `search.list`
- Any change to that use (other channels, new endpoints, other users) must be reported to YouTube
  and approved first.
- Promised in the privacy policy: if the owner revokes access, stored YouTube statistics are deleted
  within 30 days. This is a manual step today.
- When Google replies, draft answers for the owner from this section. Never invent capabilities or
  numbers.

## Open quality items (fix in future episodes, not urgent)

- **30-second format (owner, 2026-10-24).** Episodes are now 4 scenes and about 30 s (were 6 scenes,
  about 55 s). The numbers behind it, measured 2026-10-24: YouTube's Shorts feed sent episode 1 1,702
  views but episode 2 only 4 and episode 3 none; viewers fell to 54% by 0:11 and 38% by 0:16, and
  only 10% finished episode 1. Instagram gave each Reel one test batch of about 110 people, who
  watched 6-15 s of 55. Zero comments, shares or saves anywhere. Episodes 3 and 4 passed the hook
  check and did no better, so the loss is in the explanation. Recipe changes: at most 75 words (15-19
  a scene), show-don't-lecture build lines, a twist in scene 3, payoff in scene 4, and a
  `comment_question` card at the end that also opens the caption and description.
  `channel/tools/check_hook.py` checks the shape; `config/company.yaml` `min_duration_seconds` is now
  20 so the Mac doesn't hold them. Expect about 100 credits an episode (episode 5: 98.25).

- **Hooks are now a hard gate (owner, 2026-10-18).** YouTube Studio showed only 43% (episode 1) and
  46% (episode 2) of viewers staying past the first seconds, against 60-70% for Shorts that keep
  growing. Every new script follows "Hook and retention" in `channel/why-in-clay.md`: a punch of at most
  10 words, then a spoken promise of what the end shows ("Stay to the end and you'll find yours in five
  seconds"), the promised demo or answer held back until scene 6, a re-hook in scene 4 or 5, text on
  screen from the first word, and a last line that loops to the first.
  `python3 channel/tools/check_hook.py <script_manifest.json>` must pass before narration; episodes 1
  and 2 both fail it as shipped.

- Episode 1's thumbnail text is 5 words (limit 3).
- The red strip on the scene-5 chart is never named by the narration.
- The `ring`/`wave` overlay diagrams are traffic-specific. For a new topic, add a diagram type to
  `channel/tools/overlays.py` drawn from a real model or real numbers, or use cards and chains.

## How things work (gotchas learned the hard way)

- **Higgsfield sandbox:**
  - It refuses pasted base64. Move files with `media_upload` + curl PUT (header `If-None-Match: *`)
    + `media_confirm`, then curl the CDN URL.
  - Foreground commands time out at 60 s; use `background: true` and poll.
  - Episode 1's working files are in the sandbox under `~/clay/` (they may expire).
- **Narration:** use the plain `[curious]` tag only. Descriptive tags get spoken aloud.
  - The narrator is Bram (`549ff70a-...`); he fits 20-23 plain words into a 10-second scene. Long
    lines (23 words) can run over 9.5 s: trim them, don't pad. Never use textbook words to fix pace.
  - Captions: `--profile default` (the faceless profile pins captions low), 3 words / 16 characters
    a cue so one long word can't shrink every caption. Exact flags in the recipe.
  - Moving the manifest into the sandbox: a plain `cat > file <<'EOF'` heredoc or a small python
    patch in the command works fine (only base64 is refused). Keep the local and sandbox copies'
    md5 equal.
  - `channel/tools/check_takes.py` is the real check; the workflow's `verify_takes.py` missed bad takes.
- **Overlays:** `python3 overlays.py manifest captions.json in.mp4 out.mp4 --still T` renders previews.
  - Run it without `--still` for the full render, about 2 minutes in the background.
  - Timing comes from the `at`/`until` phrases looked up in `final.words.json`.
- **Tests:** Postgres data lives in `/var/lib/postgresql/wwdata`.
  - Start it: `su postgres -c "/usr/lib/postgresql/*/bin/pg_ctl -D /var/lib/postgresql/wwdata -l /var/lib/postgresql/wwdata/log start"`.
  - Run: `SKIP_SLOW=1 .venv/bin/python -m pytest -q`.
  - Databases: `waitwhy`, `waitwhy_test`, `waitwhy_mig` (scratch). A fresh container may need Postgres
    and the venv reinstalled.
- **Times:** the Mac's Postgres runs on Israel time; `db.get_engine` forces UTC sessions so labels
  saying UTC are true. The Calendar shows owner time (`timezone` in config) and UTC side by side.
- **Docker image:** it installs the package into site-packages, so it relies on `WAITWHY_ROOT=/app`.
  The compose file mounts `./channel` read-only.

## Recent commits (`main`)

- `6e73cb6`: overlays, episode importer, Docker root fix, config-copy fix, setup guide.
- `cc49ae9`: episode 1 v4 (red dots removed).
- `fd7c68c`: narration fixes + `check_takes.py`.
- `0aadee6`: rebrand to Why in Clay, autonomous mode, recipe, yt skill pack.
