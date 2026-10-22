from basic_pitch.inference import predict
from fretvision.theory.note import Note
from fretvision.theory.chord import name_chord
from scripts.audio_step_04_transcribe import ONNX_MODEL_PATH

# Chosen by experiment (see git history): found all notes of E and Em with the
# correct 3rd. Defaults missed notes; melodia_trick=False made it worse.
ONSET_THRESHOLD = 0.3
FRAME_THRESHOLD = 0.2

AUDIO_PATH = "assets/test_audio/chord_E.wav"


def transcribe_chord(audio_path):
    """Return the distinct notes heard in one strummed chord, low to high."""
    _, _, events = predict(
        audio_path,
        model_or_model_path=str(ONNX_MODEL_PATH),
        onset_threshold=ONSET_THRESHOLD,
        frame_threshold=FRAME_THRESHOLD,
    )
    midis = sorted({int(e[2]) for e in events})
    return [Note(m) for m in midis]


def main():
    notes = transcribe_chord(AUDIO_PATH)
    print(f"\n  {name_chord(notes) or '?'}\n")
    print("Notes heard:", ", ".join(n.name() for n in notes))


if __name__ == "__main__":
    main()
    