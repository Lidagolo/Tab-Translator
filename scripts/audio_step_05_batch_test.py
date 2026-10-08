"""
Step 5: Run transcription on every test audio file and print results.

Uses the transcribe() function from step 4. Groups output by file
with the expected notes so we can eyeball how well basic-pitch does
across single notes, chords, and melodies.

Run from the project root:
    python scripts/audio_step_05_batch_test.py
"""

from scripts.audio_step_04_transcribe import transcribe

# What we played in each file. Empty string = no expectation, just show output.
# Format: filename -> (description, list of expected MIDI values)
TEST_CASES = {
    "single_note_01.wav": ("open low E", [40]),
    "single_note_02.wav": ("open A", [45]),
    "single_note_03.wav": ("open D", [50]),
    "single_note_04.wav": ("5th fret low E (should = open A)", [45]),
    "chord_01.wav": ("open E major", [40, 47, 52, 56, 59, 64]),
    "chord_02.wav": ("open A minor", [45, 52, 57, 60, 64]),
    "chord_03.wav": ("open D major", [50, 57, 62, 66]),
    "melody_01.wav": ("F#3, A3, E3, G#3", [54, 57, 52, 56]),
}


def main() -> None:
    for filename, (description, expected_midi) in TEST_CASES.items():
        path = f"assets/test_audio/{filename}"
        print(f"\n{'=' * 70}")
        print(f"{filename} — {description}")
        print(f"Expected MIDI: {expected_midi}")
        print("=" * 70)

        events = transcribe(path)

        if not events:
            print("No events kept.")
            continue

        print(f"\n{'Start':>7} {'End':>7} {'Dur':>6} {'Vel':>6}  MIDI  Note")
        print("-" * 50)
        for e in events:
            print(f"{e['start']:>7.2f} {e['end']:>7.2f} "
                  f"{e['duration']:>6.2f} {e['velocity']:>6.2f}  "
                  f"{e['note'].midi:>4}  {e['note'].name()}")


if __name__ == "__main__":
    main()
