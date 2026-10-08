from scripts.audio_step_04_transcribe import transcribe

MELODY_PATH = "assets/test_audio/melody_01.wav"


def test_melody_transcribes_to_expected_notes():
    events = transcribe(MELODY_PATH)
    notes = [e["note"].name() for e in events]
    assert notes == ["F#3", "A3", "E3", "G#3"]
    