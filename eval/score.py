"""The scoreboard: run the app on every test recording and compare with what was played.

    python -m eval.score          print the scores
    python -m eval.score --save   ...and save them as the new baseline

tests/test_scoreboard.py fails if a change makes the score worse than the baseline.
"""

import contextlib
import io
import json
import sys
from difflib import SequenceMatcher
from pathlib import Path

from eval.labels import AUDIO, VIDEO
from scripts.pipeline import listen, label_of, video_to_tab

BASELINE = Path(__file__).parent / "baseline.json"


def compare(expected, got):
    """Line the two lists up in order. Returns (right, missed, extra, matched pairs)."""
    matcher = SequenceMatcher(a=expected, b=got, autojunk=False)
    pairs = [(block.a + k, block.b + k) for block in matcher.get_matching_blocks() for k in range(block.size)]
    right = len(pairs)
    return right, len(expected) - right, len(got) - right, pairs


def quietly(function, *args):
    """Run something without its progress messages cluttering the scoreboard."""
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*args)


def score_audio():
    """Notes and chords: right / missed / extra, per recording."""
    rows = []
    for path, expected in AUDIO.items():
        try:
            got = [label_of(item) for item in quietly(listen, path)]
            right, missed, extra, _ = compare(expected, got)
            rows.append({"file": path, "expected": len(expected), "right": right,
                         "missed": missed, "extra": extra, "got": got, "crashed": False})
        except Exception as error:   # a crash counts as getting everything wrong
            rows.append({"file": path, "expected": len(expected), "right": 0,
                         "missed": len(expected), "extra": 0, "got": [f"CRASH: {type(error).__name__}"],
                         "crashed": True})
    return rows


def score_video():
    """String + fret: how many of the correctly heard notes and chords were placed right."""
    rows = []
    for name, case in VIDEO.items():
        results = quietly(video_to_tab, case["video"], case["audio"], case["nut"], case["fret_12"])
        got = [(r["label"], r["positions"]) for r in results]
        expected_labels = [label for label, _ in case["played"]]
        _, _, _, pairs = compare(expected_labels, [label for label, _ in got])
        placed = sum(case["played"][a][1] == got[b][1] for a, b in pairs)
        rows.append({"video": name, "heard": len(pairs), "placed": placed})
    return rows


def totals(audio_rows, video_rows):
    return {
        "expected": sum(r["expected"] for r in audio_rows),
        "right": sum(r["right"] for r in audio_rows),
        "extra": sum(r["extra"] for r in audio_rows),
        "crashes": sum(r["crashed"] for r in audio_rows),
        "placed": sum(r["placed"] for r in video_rows),
        "heard": sum(r["heard"] for r in video_rows),
    }


def main():
    audio_rows = score_audio()
    video_rows = score_video()
    total = totals(audio_rows, video_rows)

    print("\nNOTES AND CHORDS")
    for r in audio_rows:
        mark = "ok " if r["right"] == r["expected"] and r["extra"] == 0 and not r["crashed"] else "-- "
        print(f"  {mark}{Path(r['file']).parent.name}/{Path(r['file']).name:22s}"
              f"{r['right']}/{r['expected']} right, {r['extra']} extra    got: {' '.join(r['got']) or '(nothing)'}")
    print("\nSTRING + FRET (videos with saved clicks)")
    for r in video_rows:
        print(f"  {r['video']:28s}{r['placed']}/{r['heard']} placed right")

    print(f"\nTOTAL  {total['right']}/{total['expected']} right, {total['extra']} extra, "
          f"{total['crashes']} crashed, {total['placed']}/{total['heard']} placed right")

    if "--save" in sys.argv:
        BASELINE.write_text(json.dumps(total, indent=2) + "\n")
        print(f"Saved as the baseline in {BASELINE}")


if __name__ == "__main__":
    main()
    