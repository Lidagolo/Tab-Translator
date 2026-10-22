from basic_pitch.inference import predict
from fretvision.theory.note import Note
from scripts.audio_step_04_transcribe import ONNX_MODEL_PATH

AUDIO_PATH = "assets/test_audio/chord_Em.wav"    # E major: E2 B2 E3 G#3 B3 E4

SETTINGS = [
    {"onset_threshold": 0.5, "frame_threshold": 0.3},                         # defaults
    {"onset_threshold": 0.3, "frame_threshold": 0.2},
    {"onset_threshold": 0.5, "frame_threshold": 0.3, "melodia_trick": False},
    {"onset_threshold": 0.3, "frame_threshold": 0.2, "melodia_trick": False},
]

for settings in SETTINGS:
    _, _, events = predict(AUDIO_PATH, model_or_model_path=str(ONNX_MODEL_PATH), **settings)
    midis = sorted({int(e[2]) for e in events})
    names = [Note(m).name() for m in midis]
    print(f"{settings}\n  {len(events)} events -> {names}\n")
    