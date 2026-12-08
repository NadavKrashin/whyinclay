#!/usr/bin/env python3
"""Shape gate for a Why in Clay script in the Lump format, run before any credits are spent.

    python3 channel/tools/check_hook.py channel/episodes/NNN-slug/script_manifest.json

Why this shape (measured 2026-12-08 on episodes 1-14): the platforms showed the videos and most
viewers swiped away in the first seconds (35-46% stayed on YouTube; Instagram skip rates up to 72%),
and nobody commented, shared or followed. Those episodes opened on calm objects, said "Stay to the
end and..." in their second sentence, and had no character to come back for. The old version of this
check passed all of them, so passing it never meant a video would be watched. This version checks
the things the new format depends on (see "Writing rules" in channel/why-in-clay.md):

  1. Two scenes, 17-24 words each and at most 48 in all: 15-20 seconds.
  2. The first sentence is the outcome, said to the viewer: at most 8 words, with "you" or "your",
     and not a question.
  3. Nothing asks the viewer to keep watching ("stay to the end", "wait for it", ...).
  4. Lump (`char_lump`) is in every block, and the first shot of the episode shows him.
  5. A card is on screen from the first words, so a muted viewer gets the hook at once.
  6. The last sentence is the sign-off "Lump's fine." and the last shot brings him back.
  7. The episode ends on a `comment_question` card.
  8. No advice wording: the channel says what happens, never what to do.

It cannot tell whether a script is interesting. Only the numbers after posting can.
Exit code 0 when every check passes, 1 otherwise. Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCENES = 2
MIN_SCENE_WORDS, MAX_SCENE_WORDS = 17, 24
MAX_TOTAL_WORDS = 48
MAX_FIRST_WORDS = 8
MASCOT = "char_lump"
SIGN_OFF = "lump's fine"
KEEP_WATCHING = re.compile(
    r"\b(stay (to|till|until|for) the end|stick around|wait for it|watch (to|till|until) the end|"
    r"keep watching|don't (swipe|scroll)|by the end you'll|at the end you'll)\b", re.I)
BAIT = re.compile(r"\b(you won't believe|mind[- ]?blowing|insane|did you know|have you ever wondered)\b", re.I)
ADVICE = re.compile(
    r"\b(you should|you shouldn't|you must|make sure you|always remember to|never try|don't try|try this|"
    r"try it|do this|it's safe to|it is safe to|doctors recommend|the cure|to treat it|to cure)\b", re.I)


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))


def card_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("*", "")).strip().lower()


def check(manifest: dict) -> list[tuple[bool, str]]:
    blocks = manifest.get("blocks") or []
    if not blocks:
        return [(False, "no blocks in the manifest")]
    first, last = blocks[0], blocks[-1]
    all_vo = " ".join(b.get("vo_line", "") for b in blocks)
    results: list[tuple[bool, str]] = []

    results.append((len(blocks) == SCENES, f"{len(blocks)} scenes (the Lump format has exactly {SCENES})"))
    counts = [len(words(b.get("vo_line", ""))) for b in blocks]
    off = [f"scene {b.get('n', i + 1)}: {c}" for i, (b, c) in enumerate(zip(blocks, counts))
           if not MIN_SCENE_WORDS <= c <= MAX_SCENE_WORDS]
    results.append((not off, f"every scene is {MIN_SCENE_WORDS}-{MAX_SCENE_WORDS} words" if not off else
                    f"scene length (aim for 20-23 words, limits {MIN_SCENE_WORDS}-{MAX_SCENE_WORDS}): {', '.join(off)}"))
    results.append((sum(counts) <= MAX_TOTAL_WORDS,
                    f"{sum(counts)} words in all (max {MAX_TOTAL_WORDS}, about 15-20 seconds)"))
    many = [f"scene {b.get('n', i + 1)}: {len(sentences(b.get('vo_line', '')))}" for i, b in enumerate(blocks)
            if len(sentences(b.get("vo_line", ""))) > 2]
    results.append((not many, "at most two sentences a scene" if not many else
                    f"at most two sentences a scene (the Higgsfield validator's limit): {', '.join(many)}"))

    hook = (sentences(first.get("vo_line", "")) or [""])[0]
    hw = words(hook)
    results.append((0 < len(hw) <= MAX_FIRST_WORDS,
                    f"first sentence is {len(hw)} words (max {MAX_FIRST_WORDS}): \"{hook}\""))
    to_viewer = any(w in ("you", "your", "you'd", "you're", "you'll", "you've", "yours") for w in hw)
    results.append((to_viewer and not hook.endswith("?"),
                    "first sentence gives the outcome to the viewer" if to_viewer and not hook.endswith("?") else
                    f"the first sentence must say \"you\" or \"your\" and state the outcome, not ask a question: \"{hook}\""))

    m = KEEP_WATCHING.search(all_vo) or BAIT.search(all_vo)
    results.append((not m, "nothing asks the viewer to keep watching" if not m else
                    f"cut \"{m.group(0)}\": never ask the viewer to keep watching, and no bait phrases"))
    m = ADVICE.search(all_vo)
    results.append((not m, "no advice wording" if not m else
                    f"cut \"{m.group(0)}\": say what happens, never what to do"))

    through = (manifest.get("through_line") or {}).get("asset")
    missing = [str(b.get("n", i + 1)) for i, b in enumerate(blocks) if MASCOT not in (b.get("assets_used") or [])]
    ok = not missing and through == MASCOT
    results.append((ok, "Lump is in every scene and is the through-line" if ok else
                    f"`{MASCOT}` must be in every block's `assets_used` (missing in scene {', '.join(missing) or '-'}) "
                    f"and be `through_line.asset` (now: {through})"))
    shot1 = ((first.get("shots") or [""])[0]).lower()
    results.append(("lump" in shot1, "the first shot shows Lump" if "lump" in shot1 else
                    "scene 1's first shot must show Lump already in the middle of the scenario (name him in the shot text)"))

    hook_words = hw[:4]
    early = [o for o in first.get("overlays") or []
             if o.get("type", "card") == "card" and o.get("at")
             and words(o["at"]) and words(o["at"])[0] in hook_words]
    results.append((bool(early), "a card appears on the first words" if early else
                    f"scene 1 needs a card whose `at` starts within the first four words ({' '.join(hook_words)})"))

    end = (sentences(last.get("vo_line", "")) or [""])[-1]
    signed = " ".join(words(end)) == " ".join(words(SIGN_OFF))
    results.append((signed, "ends on the sign-off \"Lump's fine.\"" if signed else
                    f"the last sentence must be exactly \"Lump's fine.\" (now: \"{end}\")"))
    last_shot = ((last.get("shots") or [""])[-1]).lower()
    back = "lump" in last_shot and bool(re.search(r"\b(pop|pops|spring|springs|snap|snaps|back|normal|whole)\b", last_shot))
    results.append((back, "the last shot brings Lump back" if back else
                    "scene 2's last shot must be the pop-back: Lump springs back to his normal shape"))

    question = (last.get("comment_question") or "").strip()
    cards = [o for o in last.get("overlays") or [] if o.get("type", "card") == "card"]
    shown = bool(question) and bool(cards) and card_text(cards[-1].get("text")) == card_text(question)
    results.append((question.endswith("?") and shown,
                    "ends on the comment question card" if question.endswith("?") and shown else
                    "scene 2 needs `comment_question` (ending in \"?\"; default \"What should Lump try next?\") "
                    f"and its last card must show that text: \"{question}\""))
    return results


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    manifest = json.loads(Path(argv[0]).read_text())
    results = check(manifest)
    for ok, msg in results:
        print(f"  {'ok ' if ok else 'FIX'}  {msg}")
    failed = sum(1 for ok, _ in results if not ok)
    print("hook check passed" if not failed else f"hook check FAILED: {failed} to fix before narration")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
