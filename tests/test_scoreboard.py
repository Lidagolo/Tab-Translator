"""The scoreboard can't get worse: every change must keep or beat eval/baseline.json."""

import json

from eval.score import BASELINE, score_audio, score_video, totals


def test_score_is_not_worse_than_baseline():
    baseline = json.loads(BASELINE.read_text())
    now = totals(score_audio(), score_video())

    assert now["right"] >= baseline["right"], f"fewer notes/chords right: {now} vs {baseline}"
    assert now["extra"] <= baseline["extra"], f"more extra notes/chords: {now} vs {baseline}"
    assert now["crashes"] <= baseline["crashes"], f"more crashes: {now} vs {baseline}"
    assert now["placed"] >= baseline["placed"], f"fewer placed on the right string+fret: {now} vs {baseline}"
    