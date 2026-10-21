from fretvision.theory.fretboard import Fretboard
from fretvision.theory.note import Note
from fretvision.theory.tuning import STANDARD_GUITAR

FB = Fretboard(STANDARD_GUITAR)   # ← standard tuning, 24 frets: copy from step 06


def positions(name):
    return sorted(FB.positions_for(Note.from_name(name)))


# positions_for

def test_note_with_several_positions():
    assert positions("F#3") == [(0, 14), (1, 9), (2, 4)]

def test_lowest_note_has_one_position():
    assert positions("E2") == [(0, 0)]

def test_below_range_has_no_positions():
    assert positions("D#2") == []

def test_note_playable_on_every_string():
    assert positions("E4") == [(0, 24), (1, 19), (2, 14), (3, 9), (4, 5), (5, 0)]

def test_highest_note_has_one_position():
    assert positions("E6") == [(5, 24)]

def test_above_range_has_no_positions():
    assert positions("F6") == []


# note_at

def test_open_string():
    assert FB.note_at(0, 0) == Note.from_name("E2")

def test_fifth_fret_matches_next_open_string():
    assert FB.note_at(0, 5) == Note.from_name("A2")


# the two methods agree

def test_every_position_plays_the_note():
    note = Note.from_name("F#3")
    for string, fret in FB.positions_for(note):
        assert FB.note_at(string, fret) == note
