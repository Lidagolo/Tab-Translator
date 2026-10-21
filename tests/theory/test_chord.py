from fretvision.theory.chord import name_chord
from fretvision.theory.note import Note
from fretvision.theory.chord import name_chord, explain_chord


def notes(*names):
    return [Note.from_name(n) for n in names]


def test_open_c_major():
    # the C chord from your photo: C on A string, E on D, G open, C on B, E open
    assert name_chord(notes("C3", "E3", "G3", "C4", "E4")) == "C major"

def test_open_a_minor():
    assert name_chord(notes("A2", "E3", "A3", "C4", "E4")) == "A minor"

def test_root_not_lowest_note():
    # C major with E in the bass: still C major
    assert name_chord(notes("E3", "G3", "C4")) == "C major"

def test_dominant_seventh():
    assert name_chord(notes("G2", "B2", "D3", "F3")) == "G dominant 7th"

def test_not_a_known_chord():
    assert name_chord(notes("C3", "C#3", "D3")) is None

def test_single_note_is_not_a_chord():
    assert name_chord(notes("A3")) is None

def test_explain_c_major():
    assert explain_chord(notes("C3", "E3", "G3", "C4", "E4")) == [
        "C: Root",
        "E: Major Third",
        "G: Perfect Fifth",
    ]

def test_explain_a_minor():
    assert explain_chord(notes("A2", "E3", "A3", "C4", "E4")) == [
        "A: Root",
        "C: Minor Third",
        "E: Perfect Fifth",
    ]

def test_explain_dominant_seventh():
    assert explain_chord(notes("G2", "B2", "D3", "F3")) == [
        "G: Root",
        "B: Major Third",
        "D: Perfect Fifth",
        "F: Minor Seventh",
    ]

def test_explain_not_a_chord():
    assert explain_chord(notes("C3", "C#3", "D3")) == []
    