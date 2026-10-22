from fretvision.theory.chord import name_chord
from fretvision.theory.note import Note
from fretvision.theory.chord import name_chord, explain_chord


def notes(*names):
    return [Note.from_name(n) for n in names]


def test_open_c_major():
    assert name_chord(notes("C3", "E3", "G3", "C4", "E4")) == "C"

def test_open_a_minor():
    assert name_chord(notes("A2", "E3", "A3", "C4", "E4")) == "Am"

def test_root_not_lowest_note():
    assert name_chord(notes("E3", "G3", "C4")) == "C"

def test_dominant_seventh():
    assert name_chord(notes("G2", "B2", "D3", "F3")) == "G7"

def test_b_minor_seventh():
    assert name_chord(notes("B2", "F#3", "A3", "D4")) == "Bm7"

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
