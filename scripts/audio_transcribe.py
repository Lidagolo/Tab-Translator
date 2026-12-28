"""
Turn a recording into notes using basic-pitch

Runs basic-pitch to detect note events, filters out likely ghost detections
(too quiet or too short or ghost harmonics), and then converts each surviving event 
into a Note object
"""

from functools import lru_cache
from pathlib import Path

import basic_pitch
from basic_pitch.inference import Model, run_inference
from basic_pitch.note_creation import model_output_to_notes

from fretvision.theory.note import Note

# used for initial testing, only called by main()
INPUT_PATH = "assets/test_audio/single_note_01.wav"


# model path
# basic-pitch comes with several model formats
# ONNX loads reliably without TensorFlow
BASIC_PITCH_DIR = Path(basic_pitch.__file__).parent
ONNX_MODEL_PATH = BASIC_PITCH_DIR / "saved_models" / "icassp_2022" / "nmp.onnx"

# basic-pitch's default settings, used for single notes
# pass them directly instead of using predict() bc it is faster
NORMAL_ONSET_THRESHOLD = 0.5
NORMAL_FRAME_THRESHOLD = 0.3
MIN_NOTE_FRAMES = 11

# more sensitive settings, used for chords 
# (quiet strings can get missed with normal ones)
CHORD_ONSET_THRESHOLD = 0.3
CHORD_FRAME_THRESHOLD = 0.2

@lru_cache(maxsize=1)
def _model():
    """Load basic-pitch's model ONCE and reuse it"""
    return Model(str(ONNX_MODEL_PATH))


def listen_grid(audio_path):
    """Run basic-pitch's model once and return its note grid"""
    return run_inference(audio_path, _model())


def grid_to_events(grid, onset_threshold, frame_threshold):
    """Cut the grid into note events using these thresholds.
    Returns basic-pitch's events: (start, end, midi, velocity, pitch_bends)."""
    _, events = model_output_to_notes(
        grid,
        onset_thresh=onset_threshold,
        frame_thresh=frame_threshold,
        min_note_len=MIN_NOTE_FRAMES,
        min_freq=None,
        max_freq=None,
        multiple_pitch_bends=False,
        melodia_trick=True,
        midi_tempo=120,
    )
    return events



# Filtering thresholds

# quieter = noise, shorter = blip
MIN_VELOCITY = 0.40
MIN_DURATION_SEC = 0.12

# Semitone intervals we treat as harmonic overtones (only applies to single notes)
HARMONIC_INTERVALS = [12, 19, 24, 28, 31, 34, 36]

# higher note is ghost if 15% quieter (up to 2 octaves)
GHOST_VELOCITY_RATIO = 0.85

# Harmonics can be as loud as real note, ghost unless clearly louder (2+ octaves)
FAR_HARMONIC = 24
FAR_GHOST_RATIO = 1.1

def _overlaps(a: dict, b: dict) -> bool:
    """Return True if events a and b overlap in time"""
    return a["start"] < b["end"] and b["start"] < a["end"]


def _is_harmonic_ghost(candidate: dict, fundamental: dict) -> bool:
    """Return True if candidate looks like a harmonic overtone:
    overlap in time, harmonic interval above, quieter than intended note
    """
    if not _overlaps(candidate, fundamental):
        return False

    semitones_above = candidate["note"].midi - fundamental["note"].midi
    if semitones_above not in HARMONIC_INTERVALS:
        return False

    ratio = FAR_GHOST_RATIO if semitones_above >= FAR_HARMONIC else GHOST_VELOCITY_RATIO
    if candidate["velocity"] > fundamental["velocity"] * ratio:
        return False

    return True


def _remove_harmonic_ghosts(events: list[dict]) -> list[dict]:
    """Drop events that look like harmonic overtones of other events"""
    kept = []
    for candidate in events:
        is_ghost = any(
            _is_harmonic_ghost(candidate, other)
            for other in events
            if other is not candidate
        )
        if not is_ghost:
            kept.append(candidate)
    return kept

def transcribe(audio_path: str, grid=None) -> list[dict]:
    """Run basic-pitch, drops fake notes, returns the real
    ones in player order. Pass 'grid' to reuse a model run.

    Each event is a dict with: note (Note), start (float), end (float),
    duration (float), velocity (float)
    """
    print(f"Transcribing {audio_path}...")
    if grid is None:
        grid = listen_grid(audio_path)
    raw_events = grid_to_events(grid, NORMAL_ONSET_THRESHOLD, NORMAL_FRAME_THRESHOLD)

    kept = []
    dropped = []

    for event in raw_events:
        start, end, midi, velocity, _pitch_bends = event
        duration = end - start

        # drop short / quiet notes
        if velocity < MIN_VELOCITY:
            dropped.append((midi, start, "quiet"))
            continue
        if duration < MIN_DURATION_SEC:
            dropped.append((midi, start, "short"))
            continue

        kept.append({
            "note": Note(int(midi)),
            "start": start,
            "end": end,
            "duration": duration,
            "velocity": velocity,
        })

    # Sort by start time so they are read in playing order
    kept.sort(key=lambda e: e["start"])

    # Remove harmonic overtone ghosts
    before = len(kept)
    kept = _remove_harmonic_ghosts(kept)
    ghosts_removed = before - len(kept)
    if ghosts_removed:
        print(f"Removed {ghosts_removed} harmonic ghost(s)")

    print(f"Kept {len(kept)} of {len(raw_events)} raw events "
          f"({len(dropped)} filtered out)")
    for midi, start, reason in dropped:
        print(f"  dropped {Note(int(midi)).name()} at {start:.2f}s ({reason})")

    return kept


def main() -> None:
    events = transcribe(INPUT_PATH)

    print(f"\n{'Start':>7} {'End':>7} {'Dur':>6} {'Vel':>6}  Note")
    print("-" * 40)
    for e in events:
        print(f"{e['start']:>7.2f} {e['end']:>7.2f} "
              f"{e['duration']:>6.2f} {e['velocity']:>6.2f}  "
              f"{e['note'].name()}")


if __name__ == "__main__":
    main()
