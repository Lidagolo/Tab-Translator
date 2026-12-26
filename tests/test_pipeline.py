"""End-to-end check on mixed_01, plus the rules for which notes belong to a chord."""

import pytest

from fretvision.theory.note import Note
from scripts.pipeline import is_fading, part_of_chord, video_to_tab

VIDEO = "assets/test_video/mixed_01_clean.mov"
AUDIO = "assets/test_video/mixed_01.wav"
NUT = (1662, 785)       # clicks saved from the website, in real video pixels
FRET_12 = (896, 908)

# (label, positions) for everything played in mixed_01, in order.
# Strings: 0 = low E ... 5 = high e.
EXPECTED = [
    ("E3", [(2, 2)]),                                          # D string, fret 2
    ("A3", [(3, 2)]),                                          # G string, fret 2
    ("E5", [(0, 0), (1, 2), (2, 2)]),                          # power chord
    ("E",  [(0, 0), (1, 2), (2, 2), (3, 1), (4, 0), (5, 0)]),  # open E
    ("G3", [(3, 0)]),                                          # open G string
    ("Am", [(1, 0), (2, 2), (3, 2), (4, 1), (5, 0)]),          # open Am
    ("A + C#", [(3, 2), (4, 2)]),                              # double stop
]


@pytest.fixture(scope="module")
def results():
    """Run the whole video once and share the result with every test that needs it."""
    return video_to_tab(VIDEO, AUDIO, NUT, FRET_12)


# the whole pipeline on mixed_01

def test_mixed_01_gives_the_known_tab(results):
    got = [(r["label"], r["positions"]) for r in results]
    assert got == EXPECTED


def test_right_handed_setting_finds_the_hand_almost_always(results):
    guesses = [r["label"] for r in results if r["hand"] is None]
    assert len(guesses) <= 1    # the open G3: fingers are off the neck


def test_open_string_without_a_hand_is_not_a_guess(results):
    assert not any(r["guess"] for r in results)    # G3 may have no hand, but it's an open string


def test_wrong_hand_setting_warns_about_guesses():
    warnings = []
    video_to_tab(VIDEO, AUDIO, NUT, FRET_12, warnings=warnings, left_handed=True)   # mixed_01 is right-handed
    assert any("fretting hand wasn't found" in w for w in warnings)


# which single notes belong to a chord's strum

A_CHORD = {"start": 1.70, "end": 4.60, "name": "A", "play": [Note(45), Note(52), Note(61)]}   # A2 E3 C#4


def note(midi, start, end):
    return {"note": Note(midi), "start": start, "end": end, "duration": end - start}


def test_quick_first_string_before_the_chord_is_part_of_it():
    assert part_of_chord(note(45, 1.38, 1.53), A_CHORD)        # A2, 0.32 s early, short


def test_long_note_before_the_chord_is_its_own_note():
    assert not part_of_chord(note(45, 1.38, 3.00), A_CHORD)    # A2 held: really played alone


def test_quick_note_not_in_the_chord_is_its_own_note():
    assert not part_of_chord(note(43, 1.38, 1.53), A_CHORD)    # G2 isn't in A


def test_chord_note_heard_again_right_after_is_still_ringing():
    assert part_of_chord(note(52, 4.70, 5.50), A_CHORD)        # E3, 0.1 s after the chord ends


def test_chord_note_played_later_is_its_own_note():
    assert not part_of_chord(note(52, 5.50, 6.50), A_CHORD)    # E3, almost a second later


# a chord fading out is not a second chord
EM = {"start": 1.10, "end": 3.20, "name": "Em", "play": [Note(52), Note(55), Note(59)]}   # E3 G3 B3


def test_quieter_tail_with_only_the_chords_notes_is_fading():
    tail = {"start": 3.80, "end": 4.30, "name": "Em", "play": [Note(40), Note(47), Note(55)]}   # E2 B2 G3
    assert is_fading(tail, EM)


def test_new_chord_right_after_is_not_fading():
    am = {"start": 3.80, "end": 5.00, "name": "Am", "play": [Note(45), Note(52), Note(60)]}    # A2 E3 C4
    assert not is_fading(am, EM)


def test_same_chord_much_later_is_played_again():
    again = {"start": 6.00, "end": 8.00, "name": "Em", "play": [Note(52), Note(55), Note(59)]}
    assert not is_fading(again, EM)
