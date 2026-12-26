"""
Turn a recording into notes using basic-pitch.

Runs basic-pitch to detect note events, filters out likely ghost detections
(too quiet or too short), and converts each surviving event into a Note
object (from fretvision/theory).

Run from the project root:
    python scripts/audio_transcribe.py
"""

from functools import lru_cache
from pathlib import Path

import basic_pitch
from basic_pitch.inference import Model, run_inference
from basic_pitch.note_creation import model_output_to_notes

from fretvision.theory.note import Note

INPUT_PATH = "assets/test_audio/single_note_01.wav"

# Model path 
# basic-pitch ships several model formats. The ONNX one loads reliably
# across TF versions; the TF SavedModel one hits version-mismatch bugs.
BASIC_PITCH_DIR = Path(basic_pitch.__file__).parent
ONNX_MODEL_PATH = BASIC_PITCH_DIR / "saved_models" / "icassp_2022" / "nmp.onnx"

# basic-pitch's own default settings, used for single notes
NORMAL_ONSET_THRESHOLD = 0.5
NORMAL_FRAME_THRESHOLD = 0.3
MIN_NOTE_FRAMES = 11   # basic-pitch's default shortest note: 11 grid columns (about 0.13 s)

# more sensitive settings, used for chords: these found every note of E and Em with the
# right third, where the normal ones missed some
CHORD_ONSET_THRESHOLD = 0.3
CHORD_FRAME_THRESHOLD = 0.2

@lru_cache(maxsize=1)
def _model():
    """Load basic-pitch's model once and reuse it."""
    return Model(str(ONNX_MODEL_PATH))


def listen_grid(audio_path):
    """The slow part: run basic-pitch's model once and return its note grid."""
    return run_inference(audio_path, _model())


def grid_to_events(grid, onset_threshold, frame_threshold):
    """The fast part: cut the grid into note events using these thresholds.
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

# --- Filtering thresholds ---
# Tune these based on your recordings. Right now they're gentle:
#   - Drop anything with velocity below MIN_VELOCITY (likely ghost / noise)
#   - Drop anything shorter than MIN_DURATION_SEC (likely spurious spike)
MIN_VELOCITY = 0.40
MIN_DURATION_SEC = 0.12 

# Semitone intervals we treat as harmonic overtones of a fundamental (2nd-8th harmonics).
# Chords are handled in audio_chord_stretches and audio_chord_names, so this only protects single notes.
HARMONIC_INTERVALS = [12, 19, 24, 28, 31, 34, 36]

# A candidate is only filtered as a ghost if its velocity is at most
# this fraction of the fundamental's velocity. 0.85 means "the ghost must
# be at least 15% quieter." Prevents filtering real notes that happen to
# be an octave up.
GHOST_VELOCITY_RATIO = 0.85

# Two or more octaves up (+24 and higher), harmonics can be as loud as the note
# itself, and a real note that high over a ringing note is rare.
# So there, only keep the candidate if it's clearly louder.
FAR_HARMONIC = 24
FAR_GHOST_RATIO = 1.1

def _overlaps(a: dict, b: dict) -> bool:
    """Return True if events a and b overlap in time."""
    return a["start"] < b["end"] and b["start"] < a["end"]


def _is_harmonic_ghost(candidate: dict, fundamental: dict) -> bool:
    """Return True if `candidate` looks like a harmonic overtone of `fundamental`.

    Conditions:
      - They overlap in time (a ghost sounds while its fundamental sounds).
      - Candidate is at a harmonic interval above the fundamental.
      - Candidate is meaningfully quieter than the fundamental.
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
    """Drop events that look like harmonic overtones of other events."""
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
    """Run basic-pitch, filter results, return a list of Note events.
    Pass `grid` (from listen_grid) to reuse a model run instead of running it again.

    Each event is a dict with: note (Note), start (float), end (float),
    duration (float), velocity (float).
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

    # Sort by start time so we can read them in playing order.
    kept.sort(key=lambda e: e["start"])

    # Remove harmonic overtone ghosts (e.g. an octave-up ghost of a real note)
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
