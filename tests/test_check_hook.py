"""channel/tools/check_hook.py: the shape gate a production run passes before narration (Lump format)."""
import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_hook", ROOT / "channel" / "tools" / "check_hook.py")
check_hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_hook)

GOOD = {"through_line": {"asset": "char_lump"}, "blocks": [
    {"n": 1, "arc_role": "hook",
     "vo_line": "A black hole would turn you into spaghetti. Gravity pulls far harder on your feet than on "
                "your head, so you stretch.",
     "assets_used": ["loc_space", "char_lump", "prop_black_hole"],
     "shots": ["WIDE: Lump already pulled as thin as a noodle, feet first, towards the black hole",
               "CU: Lump's surprised face", "MEDIUM: his feet racing ahead", "ECU: clay arrows on his legs",
               "WIDE lateral: the long orange noodle"],
     "overlays": [{"type": "card", "text": "You'd be *spaghetti*", "at": "A black hole"}]},
    {"n": 2, "arc_role": "payoff",
     "vo_line": "The odd part is that at a giant black hole, the pull is so even you'd drift in feeling "
                "nothing. Lump's fine.",
     "assets_used": ["loc_space", "char_lump", "prop_giant_hole"],
     "shots": ["WIDE: a far bigger black hole", "MEDIUM: Lump drifting in, unstretched", "CU: Lump shrugs",
               "WIDE high angle: Lump crossing the edge",
               "MEDIUM frontal: Lump pops back to his normal shape and smiles"],
     "comment_question": "What should Lump try next?",
     "overlays": [{"type": "card", "text": "What should Lump try *next*?", "at": "Lump's fine"}]},
]}


def failures(manifest):
    return [msg for ok, msg in check_hook.check(manifest) if not ok]


def test_good_script_passes():
    assert failures(GOOD) == []


def test_every_old_format_episode_fails():
    for folder in ("002-blind-spot", "004-gold-ring", "013-cat-roar", "014-mirror-flip"):
        ep = json.loads((ROOT / "channel/episodes" / folder / "script_manifest.json").read_text())
        msgs = " | ".join(failures(ep))
        assert "exactly 2" in msgs and "char_lump" in msgs, folder


def test_asking_the_viewer_to_stay_fails():
    for line in ("A black hole would turn you into spaghetti. Stay to the end and you'll see how it stretches "
                 "you out, feet first, bit by bit.",
                 "A black hole would turn you into spaghetti. Wait for it, because your feet go first and then "
                 "the rest of you follows."):
        m = copy.deepcopy(GOOD)
        m["blocks"][0]["vo_line"] = line
        assert any("keep watching" in f for f in failures(m)), line


def test_first_sentence_must_be_short_and_about_the_viewer():
    m = copy.deepcopy(GOOD)
    m["blocks"][0]["vo_line"] = ("Black holes are regions of space where gravity is extremely strong indeed. "
                                 "Feet stretch first, then legs, then all.")
    msgs = " | ".join(failures(m))
    assert "first sentence is" in msgs and "must say \"you\"" in msgs
    m = copy.deepcopy(GOOD)
    m["blocks"][0]["vo_line"] = ("What would a black hole do to you? Gravity pulls far harder on your feet than "
                                 "on your head, so you stretch.")
    assert any("not ask a question" in f for f in failures(m))


def test_scene_count_and_length():
    m = copy.deepcopy(GOOD)
    m["blocks"].insert(1, copy.deepcopy(m["blocks"][0]))
    assert any("exactly 2" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["blocks"][0]["vo_line"] = "A black hole would turn you into spaghetti. You stretch."
    assert any("scene length" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["blocks"][0]["vo_line"] = ("A black hole would turn you into spaghetti. Your feet go first. Then your legs "
                                 "follow, and then the rest of you goes.")
    assert any("two sentences" in f for f in failures(m))


def test_lump_must_be_in_every_scene_and_in_frame_one():
    m = copy.deepcopy(GOOD)
    m["blocks"][1]["assets_used"].remove("char_lump")
    assert any("char_lump" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["through_line"]["asset"] = "prop_black_hole"
    assert any("through_line.asset" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["blocks"][0]["shots"][0] = "WIDE: an empty starfield with a black hole in the middle"
    assert any("first shot" in f for f in failures(m))


def test_sign_off_and_pop_back():
    m = copy.deepcopy(GOOD)
    m["blocks"][1]["vo_line"] = ("The odd part is that at a giant black hole, the pull is so even you'd drift in "
                                 "feeling nothing at all.")
    assert any("Lump's fine" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["blocks"][1]["shots"][-1] = "WIDE: the black hole alone in space"
    assert any("pop-back" in f for f in failures(m))


def test_needs_first_card_and_question_card():
    m = copy.deepcopy(GOOD)
    m["blocks"][0]["overlays"][0]["at"] = "into spaghetti"
    assert any("first four words" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["blocks"][1]["overlays"].pop()
    assert any("comment_question" in f for f in failures(m))
    m = copy.deepcopy(GOOD)
    m["blocks"][1]["comment_question"] = "Follow for more."
    assert any("comment_question" in f for f in failures(m))


def test_advice_wording_fails():
    m = copy.deepcopy(GOOD)
    m["blocks"][1]["vo_line"] = ("The odd part is that you should hold your breath, because at a giant one you'd "
                                 "feel nothing. Lump's fine.")
    assert any("never what to do" in f for f in failures(m))
