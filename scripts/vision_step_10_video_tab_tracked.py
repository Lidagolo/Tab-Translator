import sys
import cv2
import numpy as np

from fretvision.fusion import fret_position, hand_fret, choose_position
from fretvision.tab import render_tab, describe_position
from fretvision.theory.fretboard import Fretboard
from fretvision.theory.tuning import STANDARD_GUITAR
from scripts.audio_step_04_transcribe import transcribe
from scripts.vision_step_04_combine import find_fingertips, click_two_points
from scripts.vision_step_05_frames import SETTLE_SECONDS
from scripts.vision_step_08_track_points import upright
from scripts.vision_step_09_track_guitar import neck_mask, MIN_POINTS

NAME = sys.argv[1] if len(sys.argv) > 1 else "melody_01"
VIDEO_PATH = f"assets/test_video/{NAME}_clean.mov"
AUDIO_PATH = f"assets/test_video/{NAME}.wav"


def main():
    fretboard = Fretboard(STANDARD_GUITAR)
    events = transcribe(AUDIO_PATH)

    cap = cv2.VideoCapture(VIDEO_PATH)
    cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
    rotation = cap.get(cv2.CAP_PROP_ORIENTATION_META)
    fps = cap.get(cv2.CAP_PROP_FPS)

    # which frame number belongs to which note
    note_at_frame = {round((e["start"] + SETTLE_SECONDS) * fps): e for e in events}

    # first frame: the only clicks
    ok, frame = cap.read()
    frame = upright(frame, rotation)
    nut, fret_12 = click_two_points(frame)
    clicks = np.array([[nut], [fret_12]], dtype=np.float32)

    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    features = cv2.goodFeaturesToTrack(prev_gray, maxCorners=300, qualityLevel=0.01,
                                       minDistance=8, mask=neck_mask(frame.shape, nut, fret_12))
    original = features.copy()
    current = clicks                  # tracked nut + fret 12 for the current frame

    chosen = []
    previous = None
    frame_no = 0

    while True:
        # is this frame one of the notes?
        if frame_no in note_at_frame:
            note = note_at_frame[frame_no]["note"]
            tracked_nut, tracked_12 = current.reshape(-1, 2)

            hand = None
            tips = find_fingertips(frame)
            if tips is not None:
                frets = {f: fret_position(p, tracked_nut, tracked_12) for f, p in tips.items()}
                hand = hand_fret(frets)
                if not np.isfinite(hand):
                    hand = None

            choice = choose_position(fretboard.positions_for(note), hand, previous)
            chosen.append(choice)
            previous = choice

            where = f"hand at fret ~{hand:.2f}" if hand is not None else "no hand, used fallback"
            print(f"frame {frame_no}  {note.name()}: {where} -> {describe_position(choice)}")

            # debug image for this note
            debug = frame.copy()
            for x, y in current.reshape(-1, 2):
                cv2.circle(debug, (int(x), int(y)), 14, (0, 255, 0), -1)      # green: tracked nut + fret 12
            if tips is not None:
                for x, y in tips.values():
                    cv2.circle(debug, (int(x), int(y)), 10, (0, 0, 255), -1)  # red: fingertips
            cv2.imwrite(f"outputs/debug_{NAME}_note_{len(chosen)}.png", debug)

        # move on to the next frame and update the tracking
        ok, frame = cap.read()
        if not ok:
            break
        frame = upright(frame, rotation)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame_no += 1

        new, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, gray, features, None,
                                                  winSize=(21, 21), maxLevel=3)
        keep = status.ravel() == 1
        features, original = new[keep], original[keep]
        if len(features) < MIN_POINTS:
            print(f"frame {frame_no}: lost the guitar, stopping")
            break

        motion, _ = cv2.estimateAffinePartial2D(original, features, method=cv2.RANSAC,
                                                ransacReprojThreshold=3.0)
        
        if motion is not None:
            scale = np.hypot(motion[0, 0], motion[1, 0])   # how much bigger/smaller vs the first frame
            if 0.85 < scale < 1.15:
                current = cv2.transform(clicks, motion)
            elif frame_no % 10 == 0:
                print(f"frame {frame_no}: rejected motion (scale {scale:.2f})")
        prev_gray = gray

    cap.release()

    if len(chosen) != len(events):
        print(f"\nWarning: audio heard {len(events)} notes but only {len(chosen)} were placed")
    print()
    print("\n".join(render_tab(chosen)))


if __name__ == "__main__":
    main()
    