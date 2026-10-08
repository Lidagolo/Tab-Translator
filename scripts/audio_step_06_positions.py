"""
Step 6: Transcribe audio, then show possible fretboard positions for each note.

For each detected note, list every (string, fret) position on a standard
guitar where that pitch can be played. Audio can't disambiguate which
position was actually used — vision will do that later.

Run from the project root:
    python -m scripts.audio_step_06_positions
"""

from scripts.audio_step_04_transcribe import transcribe

from fretvision.theory.fretboard import Fretboard
from fretvision.theory.tuning import STANDARD_GUITAR

INPUT_PATH = "assets/test_audio/melody_01.wav"


def format_position(string_idx: int, fret: int) -> str:
    """Turn (string_idx, fret) into a human-readable label like 'string 2, fret 5'."""
    return f"s{string_idx}f{fret}"


def main() -> None:
    fretboard = Fretboard(STANDARD_GUITAR)

    events = transcribe(INPUT_PATH)

    print(f"\n{'Time':>6}  {'Note':<5}  Possible positions")
    print("-" * 60)
    for e in events:
        positions = fretboard.positions_for(e["note"])
        pos_str = ", ".join(format_position(s, f) for s, f in positions)
        print(f"{e['start']:>6.2f}  {e['note'].name():<5}  {pos_str}")


if __name__ == "__main__":
    main()
    