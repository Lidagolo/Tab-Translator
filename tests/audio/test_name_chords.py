from fretvision.theory.note import Note
from scripts.audio_step_09_name_chords import best_chord


def notes(*midis):
    return [Note(m) for m in midis]


def test_exact_major_chord():
    name, extras = best_chord(notes(40, 47, 56))          # E2 B2 G#3
    assert name == "E"
    assert extras == []


def test_extra_note_is_ignored_but_reported():
    name, extras = best_chord(notes(40, 47, 56, 78))      # + F#5 junk
    assert name == "E"
    assert [n.midi for n in extras] == [78]


def test_power_chord():
    name, extras = best_chord(notes(40, 47))              # E2 B2
    assert name == "E5"


def test_root_is_not_always_the_lowest_note():
    name, extras = best_chord(notes(40, 45, 60))          # E2 A2 C4
    assert name == "Am"


def test_bigger_chord_wins():
    name, extras = best_chord(notes(43, 47, 50, 53))      # G B D F
    assert name == "G7"                                   # not just "G"


def test_double_stop_that_is_not_a_chord():
    name, extras = best_chord(notes(57, 61))              # A3 C#4 (a third)
    assert name is None
    