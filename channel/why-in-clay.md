# Why in Clay: production recipe

The channel's locked look, voice and format, and the exact steps a scheduled run follows to make
one episode with no human in the loop.

**Episodes 15 onward follow the Lump format below (owner's go, 2026-12-08).** Episodes 1-14 used two
older formats (six scenes and 55 s, then four scenes and 30 s). Their folders still show the file
shapes (`script_manifest.json`, `assets.json`), but do not copy their wording, their topics or their
"Stay to the end" lines.

## Why the format changed (measured 2026-12-08)

- YouTube's Shorts feed tested episode 1 (1,703 feed views) and episode 4 (599) and then stopped. Only
  46% and 35% of those views were engaged views: most people swiped away at once.
- Instagram showed all 14 Reels. Nine stopped at 107-154 people. The three that went further (frog 303,
  nuts 315, optical fibre 1,071) all had a skip rate under 36%; the others ran up to 72%.
- Nobody commented or shared, on any platform. YouTube had 2 subscribers and Instagram 1 follower.
- Every one of those episodes passed the old hook check and scored 95.5 in QC. Those gates check
  that a video is well made, not that anyone wants it.
- What the episodes had in common: calm objects on a table in the first frame (spoons, an arrow, a
  glass tube), mild topics already covered by bigger channels, "Stay to the end and..." as the second
  sentence of every script, a slow narrator, and nothing to follow from one video to the next.
- The one Reel with a living character in trouble (the frog) had the lowest skip rate (27%) and the
  longest watch time (57% of the video).

## Channel DNA (locked; change only when the owner asks)

| | |
|---|---|
| Name | Why in Clay (handle `@whyinclay`) |
| Promise | What would happen to you? Lump, a clay test dummy, finds out in 20 seconds |
| Star | **Lump** (made 2026-12-08): a small tangerine-orange clay figure with a big round head, big white eyes and a signal-red scarf. Reference: `channel/brand/lump.json` (job `56c438b0-149c-42cd-8482-2b262a7f0f38`, picture `channel/brand/lump.jpg`). He is in every scene and in the first frame of every episode. Things happen TO him: he is stretched, squashed, frozen, floated, puffed up. He bends like clay and is never hurt like a person: no blood, wounds, bones, screaming or crying. In the last shot of every episode he pops back into his normal shape |
| Format | 9:16, **2 scenes** generated as 10 s clips, five hard-cut shots per scene (cuts at 2/4/6/8 s); each clip is trimmed to its line (step 6a), so a finished episode runs **15-20 s** |
| Cost | About **50 credits**: 2 clips at 20, four to six images at 1.25, narration, thumbnail and cover. Stop and ship what passes at 100. (The 200 hard cap is only for fixing a problem the owner reported) |
| Look | Higgsfield explainer preset **Claymotion** (`1de0f39e-c602-4b00-b54a-38440c7f63f7`). Style key image job `313e8a54-0203-4435-9f21-af07936fc570`. Style formula: `channel/style.txt`, pasted verbatim into every image and video prompt |
| Motion token | `smooth simple handcrafted motion, subtle stop-motion feel` (dimensional style: no "3D render" in negatives) |
| Palette | sky blue, grass green, warm sand, cream; Lump's tangerine orange; signal red ONLY on Lump's scarf and on warning marks |
| Narrator | **Bram** (owner's pick, 2026-10-16), `voice_id 549ff70a-3ee7-4f04-a4d9-89a24fab7709`, `voice_type preset`, model `text2speech_v2` variant `elevenlabs`. Any pace from 2.6 to 3.4 words/second is fine: a brisk read is no longer retaken (step 3) |
| Prompt format (every line) | `[curious] {line}`: one plain tag, nothing else. Descriptive brackets and per-line moods can get SPOKEN aloud (episode 1: "Matter 2008", "Supposed to you, here's the surprise") |
| Captions | large and raised clear of the Shorts UI, sentence case, max 3 words and 16 characters a cue: `audio_to_captions.py ... --max-words 3 --max-chars 16`, then `subtitle_paper_burn.py --style bold --no-caps --font-key montserrat --stroke-frac 0.045 --profile default --single-line --fontsize-frac 0.040 --bottom-frac 0.32 --maxw-frac 0.72`. Use `--profile default`: the `faceless` profile pins captions at 83% height whatever `--bottom-frac` says. The tool picks ONE size for the whole video that fits the longest cue, so one long word shrinks every caption; that is why cues are capped at 16 characters |
| On-screen text | `channel/tools/overlays.py`: torn-paper scraps in the upper third, sentence case, ink brown with one signal-red key word. Two per episode: the hook card from the first word and the question card at the end; one more (a `stat` or a short `chain`) only if scene 2 needs it. The clay scenes themselves stay text-free (video models garble letters) |
| Thumbnail | 16:9, `nano_banana_pro` 4k, clay medium, Lump in the middle of the scenario (use his reference), hook text 3-4 words baked in and checked letter for letter |

## Writing rules

- **The episode is a question about the viewer: "What happens if you...?"** The title is that
  question ("What Happens If You Fall Into a Black Hole?"). The answer is shown on Lump.
- **Frame one: Lump is already in the middle of it.** Shot 1 of scene 1 is the most extreme picture
  in the episode and it is already moving: Lump pulled as thin as a noodle above the black hole, Lump
  waist-deep in quicksand, Lump puffed up like a balloon outside a spaceship. No set-up shot, no "this is Lump", no empty
  set, no object on a table.
- **First sentence: the outcome, said to the viewer, in at most 8 words.** It says "you" or "your"
  and gives the answer straight away: "A black hole would turn you into spaghetti." Never a question
  ("Have you ever wondered..."), a definition, a date or a name. (Eight words is also the
  Higgsfield validator's limit for a cold open.)
- **Never ask the viewer to keep watching.** No "stay to the end", "wait for it", "watch till the
  end", "keep watching". Episodes 3-14 all said it in their second sentence. The reason to stay is
  the next thing that happens to Lump.
- **Two scenes, two sentences each, 20-23 plain words a scene, 40-46 in all.** (The validator
  allows at most two sentences a block.)
  - Scene 1 (`arc_role: hook`): the outcome (the first sentence), then how it starts: one step of
    the real mechanism, which the viewer sees happen to Lump ("Gravity pulls far harder on your feet
    than on your head, so your feet race ahead and you stretch").
  - Scene 2 (`arc_role: payoff`): one sentence in which it gets worse or flips ("The odd part is
    that at a giant black hole, the pull is so even you'd drift in without feeling a thing"), then
    the sign-off, **"Lump's fine."**, as the last sentence. Those two words end every episode, said
    while Lump pops back into shape. The catchphrase is the series' signature, so write it exactly.
- **Worked example** (also the passing case in `tests/test_check_hook.py`, where the shots, cards
  and fields are written out):
  - Scene 1: "A black hole would turn you into spaghetti. Gravity pulls far harder on your feet than
    on your head, so you stretch." Shot 1: Lump already pulled as thin as a noodle, feet first.
  - Scene 2: "The odd part is that at a giant black hole, the pull is so even you'd drift in feeling
    nothing. Lump's fine." Last shot: Lump pops back to his normal shape and smiles.
  - Hook card: "You'd be *spaghetti*". End card: "What should Lump try *next*?"
- **Plain, spoken words (owner, 2026-10-16).** Write the way you'd tell a friend. No textbook or
  thesaurus words. Numbers are written as words, at most one number a scene, "roughly" over false
  precision.
- **Show, don't lecture.** Every sentence names something the viewer SEES happen to Lump in that
  scene. No fact without a picture. Something visibly changes on every cut.
- **Funny because he's clay, never because he's hurt.** The narrator is deadpan; Lump looks
  surprised, puzzled or pleased, never in pain. No blood, no wounds, no bones, no screaming, no
  crying, no lasting damage: he bends, flattens, stretches, puffs up, and pops back. Skip any
  scenario that can't be shown that way.
- **Facts, never advice.** Every claim traces to a primary or reputable source found this run, at
  least two, URLs in the manifest's `sources`. Say what happens; never say what to do, what is safe,
  how much, or how to treat anything. Never invent a figure, study or quote. Where the honest answer
  is "it depends" (a small black hole and a giant one differ), that difference is usually the twist.
- **Topics children could copy are out.** Skip anything flagged `imitable` in `seeds/topics.json`,
  and anything a child could try at home and be hurt by (holding your breath, eating things that
  aren't food, mixing chemicals, touching very hot or very cold things). `medical` and `safety`
  flags are allowed in this format, as facts only. Skip `legal`, `financial` and `breaking_news`.
- **End on a question card**, recorded as the payoff block's `comment_question` and shown as its
  last card from the words "Lump's fine" (on screen, not spoken). Default: "What should Lump try
  next?". Use a sharper one when the episode has it ("Sink or float: what did you guess?"). It is
  also the first line of the `caption` and `description` (step 8).
- **Text from frame one:** scene 1's first card starts on the first words (its `at` is within the
  first four words), in different words from the voice, so a muted viewer gets the hook at once.
- **Through-line:** `through_line.asset` is `char_lump`. The script validator requires it in every
  block's `assets_used`, and he is in every scene anyway.
- **Direction of travel:** for anything that moves, state which way it faces and moves in the shot
  text, and put the reverse motion in the negatives (episode 1 had a car reversing at 0:37).
- **Shots:** five per scene, a different size and angle on every cut, Lump in at least four of the
  five. Scene 1 shot 1 is the frame-one picture above. Scene 2's last shot is the pop-back: Lump
  springs back to his normal shape, whole, and smiles at the camera. Use at least one cutaway or
  diagram-like clay shot (arrows stamped in clay, a cross-section) when the mechanism needs it, with
  no letters.
- **On-screen text.** Give the blocks an `overlays` list (format in the `overlays.py` docstring).
  The hook card names what is happening in plain words ("You'd be *spaghetti*"); the end card is the
  `comment_question`, with `"at": "Lump's fine"` and `"dur": "rest"` so it stays up to the last frame. Sentence case, at most 2 short lines, one red key word, never a new claim, never
  a card that only echoes the voice. Keep each `chain` step to about 12 characters.
- **Title and thumbnail:** run `python3 .claude/skills/yt-package/title.py --title "..." --thumb "..."`
  and fix every `x` it reports when you can. The thumbnail text must not repeat the title's words.
- Use the yt-* skills' rules and tools, but skip their closing "ship it, or change it?" question.
  Scheduled runs never stop to ask.

## The ten pilots (episodes 15-24)

The format is on trial. The bar, from `pilot_targets` in `config/company.yaml`: on YouTube at least
60% of views are engaged views (was 35-46%); on Instagram the skip rate is at most 30% (was 27-72%);
at least one new follower per 1,000 views. The app's Analytics page shows these per episode under
"Did people stay?". Record each pilot in `channel/episodes.json` with `"format": "lump"` and
`"pilot": N`. After pilot 10 has been live for three days the numbers decide: keep and scale this
format, or test a serial clay story with a fixed cast next. A production run in the cloud cannot read
those numbers (they live on the owner's Mac), so it never judges the pilots itself and never changes
the format on its own.

## Run steps

The step-by-step notes below were learned on episodes 1-14 and still apply to the tools; where a
note mentions four scenes, a 30-second line or a promise, the Lump format's numbers (two scenes,
20-23 words a scene, no promise) win. Each step names the Higgsfield workflow script to use. Load `get_workflow_instructions` for
`faceless-video`, `narration`, `video-montage` and `thumbnail-generation` at the start of a run and
follow them, except where this file says otherwise.

0. **Held episodes first.** Run `python3 scripts/qc_episode.py --all` (needs `pip install -e .` once,
   and ffmpeg). It runs the exact check the owner's Mac runs on import. Any episode it reports as HELD
   was never posted: fix that one first (re-edit in the sandbox where possible, which costs no
   credits), check it again, update its `video_url`, and push, before starting a new episode.
   **Credit guard.** Call `balance`. If below 200 credits, stop: make nothing new and report
   "paused: N credits left". A 2-scene episode should cost about 50 credits (the old 4-scene ones
   cost about 100); record the real figure. Never buy credits or change the plan.
1. **Topic.** Take the highest-scoring topic in `seeds/topics.json` that has `"format": "lump"`,
   whose slug is not in `channel/episodes.json`, and whose `risk_flags` hold nothing but `medical`
   or `safety` (skip `imitable`, `legal`, `financial`, `breaking_news`). Score = the weighted sum of
   its `scores` using `topic_scoring_weights` in `config/company.yaml`. The topics without a
   `format` are the old explainer list: leave them unused. Don't make two episodes in a row from the
   same `category`.
   **Topic refresh first, on Monday runs or when fewer than 10 unused unflagged topics remain:** find
   what is working right now and add 5-8 new topics to `seeds/topics.json` before picking.
   - Use the yt-viral skill: collect the latest 15-30 Shorts from 4-6 public "what happens if" and
     body-or-danger explainer Shorts channels (Zack D. Films and channels like it;
     `yt-dlp --flat-playlist -J <channel>/shorts`, public listings only; if yt-dlp can't reach
     YouTube, use web search for recent popular "what happens if" Shorts), run `swipe.py --min 2.0`,
     and note which questions beat their own channel's median by 2x or more.
   - Turn those into topics in our format (a "what happens if you..." question with a settled,
     sourced answer that can be shown on Lump without hurting him). Never copy a video: take the
     question, find our own angle and our own sources.
   - Same shape as the existing `"format": "lump"` entries (slug, title, category from
     `content_categories`, angle, `first_frame`, summary, keywords, risk_flags, the seven scores,
     reasoning), plus `"format": "lump"`, `added_on` (YYYY-MM-DD) and
     `inspired_by` (the video URL and its multiple, or the search that led to it). Skip near-duplicates
     of existing topics. Scores stay editorial judgements; say so in `reasoning`.
   - Commit the list change with the episode. If nothing beat 2x, add nothing and say so in the report.
2. **Research + script.** Search the web, fact-check, and write `channel/episodes/NNN-slug/script_manifest.json`
   in the shape of episode 13's (`channel/episodes/013-cat-roar/`), with **two blocks**: `vo_line`,
   five `shots` (vary size and angle on every cut, no OTS, no humans: Lump is the only character),
   `assets_used` (max 7: location first, `char_lump` always), `through_line_state` (what state Lump is
   in) and `audio` (2-4 diegetic clay SFX cues: stretches, squelches, a pop for the pop-back). No
   `promise` and no `delivers_promise`. Set `through_line.asset` to `char_lump`.
   Validate with `validate_motion_script.py --script script_manifest.json --duration-seconds 20`
   until `valid: true`. The Higgsfield validator is built for 10-second lines of 20-23 words, which
   is exactly this format's scene length, so `--duration-retry-blocks` should not be needed. Its
   other rules still apply (at most two sentences a block, a cold open of at most 8 words), and the
   writing rules above are built to fit them. **Pilot 1 is the
   first two-block script this validator has seen.** If it rejects the script only for having two
   blocks or for its arc roles, write the exact message into `HANDOFF.md`, fix everything else it
   reports, and carry on: `check_hook.py` is the gate for the shape.
   **Pilot 1 (episode 15) result:** the validator accepts two blocks with `"arc": {"hook": 1, "build": [],
   "payoff": 2}` and no `turn` key (it rejects a missing `build`, and a `turn` that points at a block whose
   `arc_role` isn't `turn`). Its word count can run one higher than `check_hook.py`'s (it counted 24 where
   check_hook counted 23), so keep each line at 22 by check_hook's count to stay inside its 20-23.
   Then run `python3 channel/tools/check_hook.py channel/episodes/NNN-slug/script_manifest.json`
   until it prints "hook check passed" (no credits). It checks the Lump shape: 2 scenes, 17-24 words
   a scene and at most 48 in all, a first sentence of at most 8 words that says "you", no request to
   keep watching anywhere, Lump in every block and in the first and last shot, the "Lump's fine."
   sign-off, a card on the first words, the `comment_question` card, and no advice wording.
3. **Narration first** (cheap; it proves the script fits before the 40-credit video spend). One
   `generate_audio_batch` with both lines in the format
   `[curious] {line}` (this overrides the narration workflow's timecode format, which leaked words).
   Convert with the narration workflow's reverse-trim recipe, then measure each take with
   `bash $HF_WORKFLOWS/narration/scripts/speech_metrics.sh work/voices/voiceNN.wav --text '<line>'`:
   it must show `pauses=0`, a pace of at most 3.4 words/s, and a take no longer than 9.3 s so it
   fits its 10 s clip; 20-23 words come out at about 6.5-8.8 s. **A take the tool calls RUSHED
   (over 2.9 words/s) is fine up to 3.4: do not retake it for speed.** The notes below on slowing
   Bram down were written for the old format and now only matter above 3.4 words/s. Retake only for
   wrong words, a pause inside the line, or a take over 9.3 s. Then run `python3 check_takes.py script_manifest.json work/voices`
   (upload `channel/tools/check_takes.py` to the sandbox). It fails any take containing words that are
   not in the script. The workflow's own `verify_takes.py` is NOT enough: it passed all three bad
   takes in episode 1. The captions show script words, so they hide spoken mistakes. Regenerate only
   failing lines (max 3 attempts per line; the third needs new words).
   When Bram reads a line RUSHED, cutting words usually makes him faster still (episodes 6 and 7: 2.92
   -> 2.97 and 2.91 -> 3.01 words/s). Break the line up instead: a second sentence or a comma pair
   ("Because its old spot, right below, is already full.") slowed both to 2.5-2.8. A full stop alone
   may not help: in episode 9 he read "...under it. So the top..." at the same 3.19 as the run-on
   version; the comma pair ("But the top, up high, has...") brought it to 2.48.
   Short scene-1 lines rush most (episode 10: 3.19, then 3.14 with a comma pair). Adding a short clause
   ("...across the map. They bend, stay to the end, and...") brought it to 2.78. The validator allows
   only two sentences a block and a cold open of at most 8 words, so attach the clause to the second
   sentence, not as a third; words added anywhere must still keep the episode at 75 (episode 10 re-recorded
   line 2 two words shorter to make room).
   Line 1 is the one Bram rushes most: episodes 10 and 13 both needed all three takes for it (episode 13
   never got under 2.9: 3.38, 3.10, 3.02). Write the hook line with its pause built in from the first take
   (an 8-word punch, then a clause like "It can't, so..." before the promise) rather than a bare promise.
   Count words with `check_hook.py` before generating a retake: its count is the one that gates (it
   counted 20 where a hand count said 19), and a retake that pushes the episode past 75 forces a second
   retake elsewhere.
4. **Assets.** Lump first: copy `id` and `desc` from `channel/brand/lump.json` into `assets.json` as
   `char_lump`. Never regenerate him. Then `generate_image_batch`, `seedream_v5_pro`, `1k`, style key
   `313e8a54-...` as `image_references`: one or two locations (9:16, empty sets) and up to three props
   (1:1 on a plain pale sky-blue background). Keep it to four to six images. If the scenario needs
   Lump in a state the video model has to hold (pulled as thin as a noodle, flat as a pancake, puffed
   up like a balloon), make one extra reference of him in that state, with his job id AND the style
   key as `image_references`, and name it `char_lump_<state>`; without it the model tends to keep
   him normal. Sets must contrast with tangerine orange: no orange, sand-orange or terracotta floor
   behind him. Look at every image before using it and regenerate any set
   that clashes with the props (episode 1's first highway came out sand-coloured and hid the sand cars).
   Write `assets.json` (`{name: {id, desc}}`).
5. **Scenes.** `python3 channel/tools/build_blocks.py channel/episodes/NNN-slug > block_reqs.json`,
   then one `generate_video_batch` with that array (two clips, 20 credits each). Wait with
   `jobs_wait`. Check each clip: audio stream present, about 4 cuts near 2/4/6/8 s, frames match the
   sets and props, no humans or text, and **Lump looks like his reference in every shot** (orange,
   big head, big white eyes, red scarf; one of him, never two). Scene 1 must open on him already in
   the scenario, and scene 2 must end with him back in his normal shape.
   Look at a strip of frames every 0.5 s for each shot, not one frame per shot: reversing cars and
   stray objects only show up as motion.
   Regenerate a scene only for a named failure (wrong style, missing audio, a human or text on
   screen, Lump off-model or missing, a shot that shows him hurt rather than bent), at most twice.
   A through-line that should sit INSIDE something (light in a fibre, a bubble in a pipe) needs a
   reference image that shows it inside that thing, not a loose prop: episode 12's first pulse image
   was a red ball on a plain background, and the video model rolled that ball along OUTSIDE the glass
   in three of four scenes (contradicting "light can't escape"). A second reference (a small red glow
   inside a short clear tube) plus "a red ball, anything red outside the glass" in the negatives fixed
   scenes 1 and 2; scene 4's retake still floated the dot outside the tube in its first two shots, so the
   final scene 4 is spliced from the good shots of both takes (ffmpeg trim + concat, no credits).
6. **Assemble + captions + upload** in background `sandbox_exec` calls: `media_upload` first, then
   the assembly in 6a (NOT `finish_video.sh`: its gate rejects any take under 7.2 s of speech, and
   it centres each line, which would cut the frame-one picture), the caption fragment, the overlays
   (6b), then the PUT. Gotchas:
   - The sandbox refuses pasted base64 files. Upload the manifest with `media_upload` and curl it.
   - Presigned PUTs need the header `If-None-Match: *`.
   - Call `media_upload` for the video right before its PUT, not at the start of the run: the URL
     can fail with ExpiredToken after about 20 minutes although it says 24 h (episode 5).
   - The assembler sidecar names voices `v_000.wav`...; symlink `work/voices/voiceNN.wav` to those
     names in a separate folder and pass it as `--voice-dir` with `--per-block`.
   - Lines with numbers align badly (Whisper writes digits). Add `--minimum-similarity 0.70` after
     confirming the take says the right words.
   - Captions: the flags in Channel DNA (raised to about 68% height, large, `--profile default`).
     Check one frame per scene: the caption must sit above the Shorts title/handle area and stay
     clear of the right-hand buttons (inside the middle ~72% of the width).
   - `sandbox_exec` foreground calls time out at 60 s; run long work with `background:true` and poll.
     When polling a background job, save its pid (`echo $! > job.pid`) and test `kill -0 $(cat job.pid)`;
     `pgrep -f name` matches the polling command itself and reports "running" forever (episode 6).
   Inspect frames at a few cue midpoints before `media_confirm`.
6a. **Assemble with the dead-air trim** (no credits; every run). Download the two clips as
   `work/blocks/block01.mp4`, `block02.mp4` and write a small sidecar `sidecar_in.json`:
   `{"clip_seconds": 10, "sfx_vol": 0.12, "per_block": [{"n": 1, "clip": "block01.mp4", "voice": "v_000.wav"}, ...]}`.
   Run `python3 trim_dead_air.py --sidecar sidecar_in.json --blocks-dir work/blocks --voice-dir vdir
   --out-dir trimmed --pad 0.3 --first-lead 0.15 --last-tail 1.2` (upload
   `channel/tools/trim_dead_air.py`). The short lead puts the first word on the first frames; the
   1.2 s tail keeps the pop-back and the question card on screen (the Mac holds any silence of 1.5 s
   or more, so never go past 1.3). **Scene 1 keeps its start** (`trim_start_s: 0`, so the frame-one
   picture is the first frame of the episode) **and scene 2 keeps its end** (set `trim_start_s` so
   the cut runs to the end of the clip, where the pop-back is). It cuts each clip to its line plus
   the pad each side, mixes the clip's own sound under the voice, joins the scenes and normalises to
   -16 LUFS, so no gap between lines reaches the 1.5 s the Mac holds (episode 2 v2), and writes a new
   sidecar. A 6.5-8 s line keeps only 7-8.5 s of the 10 s clip, and centring the cut would shave
   about 1.4 s off both ends, leaving the first and last shots as sub-second flashes and possibly
   cutting the scene's key moment. So find each clip's cuts
   (`ffmpeg -i blockNN.mp4 -vf "select='gt(scene,0.25)',showinfo" -f null -`) and set `trim_start_s`
   in each `per_block` entry to start on a cut (often 0, dropping the closing "settle" shot), so every
   shot left is at least about 1 s and the moment the line is about stays in. Caption the trimmed
   When the line needs more of the clip than a cut-aligned start leaves (the tool clamps `trim_start_s`
   to clip length minus line length, which can leave a 2-3 frame flash of the skipped shot), cut that
   shot out first and hold the last frame for the shortfall: `ffmpeg -ss <cut> -i blockNN.mp4 -vf
   "tpad=stop_mode=clone:stop_duration=0.35" -af "apad=pad_dur=0.35" ...`, then `trim_start_s` 0
   (episode 10, scene 4). Never `pkill -f` in the sandbox: it matches and kills its own shell.
   A spliced or held clip must still be at least as long as its line plus pad and tail
   (`--last-tail 1.2` on the last scene), or the joined video ends before the audio and the Mac's
   `frame_count` check holds the episode (episode 16, pilot 2: 396 frames against 399). Before
   captioning, compare the video and audio durations of `final_clean.mp4` with `ffprobe`; if the video
   is short, hold the last frame (`tpad=stop_mode=clone`) by the difference.
   `final_clean.mp4` with `audio_to_captions.py ... --per-block <new sidecar> --voice-dir vdir`, and pass
   `--assembly <new sidecar>` to `overlays.py` in 6b so the scraps follow the shorter scenes. Episodes
   come out 15-20 s long. Look at the first frame of the finished file: it must show Lump, in the
   scenario, with the hook card on screen.
6b. **Overlays** (no credits): upload `channel/tools/overlays.py` and the manifest, then
   `python3 overlays.py script_manifest.json work/output/final.words.json work/output/final.mp4 final_v.mp4 --still T ...`
   writes overlay previews: composite and look at one per overlay, fix overlaps or wrong timing, then run
   it without `--still` (background, about 2 minutes) and PUT `final_v.mp4` as the episode video.
   It fails loudly if an `at`/`until` phrase is not in the captions.
   The `--still` PNG covers only the top ~42% of the frame (1440x1074 on a 1440x2560 video): composite
   it with `overlay=0:0` on the full frame. Don't use `scale2ref`, which squashes the video into that
   band and makes cards look as if they cover the subject (episode 6 nearly moved good cards because of it).
   A card's `y` must stay inside that band (about 0.40 or less): at `y` 0.55 the card was silently cut
   off and never showed (episode 15). Lump's head sits in the top fifth of a WIDE shot and fills the top
   half of a CU, so look at each card over every shot it spans. Episode 15's fix: the hook card at `y` 0.37
   with `"delay": -0.15` and `"dur": 1.95` (frame one to the cut, so it never covers his face in the CU
   that follows), plus a second card at `y` 0.37 for the shots after the CU. A card pops in over about
   0.17 s, so the hook card is fully readable before the first word.
7. **Thumbnail and cover.** Follow `thumbnail-generation` with the faceless Phase-8b handoff
   (non-photoreal clay medium, no humans, one variant), with Lump's job id as a reference so he is
   in the picture, in the middle of the scenario and looking at the camera. Verify the baked text.
   Upload it.
   Also make a **9:16 cover** for TikTok and Reels: same scene and hook text, composed for portrait
   (text in the upper-middle third, clear of the bottom 20% where the app's buttons sit). Export it as a
   1080x1920 JPEG under 2 MB, verify the text letter for letter, upload it, and record it as `cover_url`.
   TikTok rejected episode 1's 25 MB landscape PNG; the app's fallback letterboxes the thumbnail.
   On a 9:16 cover, `bake_text_overlay.mjs` keeps a long hook on one line (it ignores line breaks), so
   "NO STRINGS ATTACHED" ran off both edges (episode 6). Then draw it on two lines yourself: ImageMagick
   with `/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf`, white fill over a dark-brown
   stroke pass, about 118 pt on 1080 px wide.
   For the text-free cover, ask for "plenty of plain open sky in the upper half", not "an empty band of
   sky": the model drew that literally as a lighter strip with hard edges (episode 9).
7b. **The Mac's check, before anything is pushed.** Write the episode's `channel/episodes.json` entry
   (step 8), then run `python3 scripts/qc_episode.py N --file <final video>`. It must end with "would be
   approved and posted automatically" (exit code 0). Anything else means the Mac would hold the episode
   and it would never be posted: fix the named check and run it again. Episode 2 was held for 1.6 s of
   silence between scenes (the limit is 1.5 s); keep every gap between lines under about 1 s (step 6a).
8. **Record.** Append the episode to `channel/episodes.json` in episode 14's shape, plus
   `"format": "lump"` and `"pilot": N` (episode 15 is pilot 1): urls, credits spent
   (balance before minus after), sources, known issues, `category`, `description` and `hashtags`
   (yt-seo rules; at most 5, as TikTok allows no more; the app keeps `#shorts` for YouTube only and
   drops it elsewhere; use `#shorts`, `#whatif`, `#science`, one topic tag and `#claymation`),
   `caption` and `description` that both open with the `comment_question` and name Lump once,
   `cover_url`, and `checks` with `narration_strict`, `captions` and `visual_review`
   set to `passed` only if that check really ran and passed. Use status `produced_not_published` (once an episode is
   confirmed live, a session sets it to `published` with a `posted` map of links: the importer never
   touches `published` entries, so a reset or restored database can't post it twice). The
   app's `import_episodes` job picks it up from there, runs the same check as step 7b, and publishes at
   the next free slot. Update `HANDOFF.md` (latest episode, credits left, any new
   open items), then commit `channel/` and `HANDOFF.md` and push to `main`, the only branch. The app on
   the owner's Mac pulls `main`, so an unpushed episode never gets published. If the push is rejected,
   `git pull --rebase` and push again. Never force-push.
9. **Report** in the final message: the video and thumbnail links, title, description draft
   (`yt-seo` rules), the sources, what failed and was fixed, and credits spent and remaining.

## Hard limits (never crossed, never asked about)

- Never publish anywhere from a scheduled run until the publishing app is deployed with platform
  accounts connected. Until then a run ends with links, not posts.
- A pilot should cost about 50 credits; at 100, stop regenerating, ship what passes and report the
  gap. Never spend more than 200 credits on one episode. The one exception: fixing a problem the owner reported may go past 200 (the
  200-credit balance floor still applies).
- Never fabricate analytics, facts, sources or test results. If a check could not run, say so.
- Never use a real person's likeness or voice, and never use copyrighted characters or music.
- Never show Lump bleeding, wounded, screaming or crying, never give advice, and never make an
  `imitable` topic. Never change the format or drop Lump from a scheduled run.
