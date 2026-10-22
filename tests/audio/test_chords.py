from scripts.audio_step_07_chords import transcribe_chord
from fretvision.theory.chord import name_chord


def test_e_major_recording():
    assert name_chord(transcribe_chord("assets/test_audio/chord_E.wav")) == "E"

def test_e_minor_recording():
    assert name_chord(transcribe_chord("assets/test_audio/chord_Em.wav")) == "Em"
    