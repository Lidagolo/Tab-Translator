from fretvision.fusion import fret_position, hand_fret, choose_position
from fretvision.tab import render_tab, describe_position
from fretvision.theory.fretboard import Fretboard
from fretvision.theory.tuning import STANDARD_GUITAR
from scripts.audio_step_04_transcribe import transcribe
from scripts.vision_step_04_combine import find_fingertips, click_two_points
from scripts.vision_step_05_frames import grab_frame, VIDEO_PATH, AUDIO_PATH, SETTLE_SECONDS


def main():
    fretboard = Fretboard(STANDARD_GUITAR)
    events = transcribe(AUDIO_PATH)

    chosen = []
    previous = None

    for i, e in enumerate(events, start=1):
        note = e["note"]
        frame = grab_frame(VIDEO_PATH, e["start"] + SETTLE_SECONDS)

        hand = None
        tips = find_fingertips(frame)
        if tips is not None:
            print(f"\nNote {i} ({note.name()}): click the NUT, then the 12th FRET")
            nut, fret_12 = click_two_points(frame)
            frets = {finger: fret_position(p, nut, fret_12) for finger, p in tips.items()}
            hand = hand_fret(frets)

        candidates = fretboard.positions_for(note)
        choice = choose_position(candidates, hand, previous)
        chosen.append(choice)
        previous = choice

        where = f"hand at fret ~{hand:.2f}" if hand is not None else "no hand found, used fallback"
        print(f"  {note.name()}: {where} -> {describe_position(choice)}")

    print()
    print("\n".join(render_tab(chosen)))


if __name__ == "__main__":
    main()
