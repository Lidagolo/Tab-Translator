import sys
import cv2
import numpy as np

from fretvision.fusion import fret_position, hand_fret, choose_position
from fretvision.tab import render_tab, describe_position
from fretvision.theory.fretboard import Fretboard
from fretvision.theory.tuning import STANDARD_GUITAR
from scripts.audio_step_04_transcribe import transcribe
from scripts.vision_step_04_combine import find_fingertips, click_two_points, neck_box
from scripts.vision_step_05_frames import SETTLE_SECONDS
from scripts.vision_step_08_track_points import upright
from scripts.vision_step_09_track_guitar import pick_features, MIN_POINTS

NAME = sys.argv[1] if len(sys.argv) > 1 else "melody_01"
VIDEO_PATH = f"assets/test_video/{NAME}_clean.mov"
AUDIO_PATH = f"assets/test_video/{NAME}.wav"

HAND_BOXES = [(-0.1, 1.5), (-0.1, 0.8), (0.6, 1.5)]   # whole neck, lower half, upper half


def open_video(video_path):
    """Open the video without auto-rotation; return it plus its rotation."""
    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
    rotation = cap.get(cv2.CAP_PROP_ORIENTATION_META)
    return cap, rotation


def first_frame(video_path):
    """The first frame, upright. The user clicks the nut and fret 12 on this."""
    cap, rotation = open_video(video_path)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise ValueError(f"could not read a frame from {video_path}")
    return upright(frame, rotation)


def find_hand(frame, nut, fret_12):
    """Which fret the fretting hand is at (or None), plus the box and fingertips used."""
    for t0, t1 in HAND_BOXES:
        box = neck_box(frame.shape, nut, fret_12, t0, t1)
        tips = find_fingertips(frame, box)
        if tips is not None:
            frets = {f: fret_position(p, nut, fret_12) for f, p in tips.items()}
            hand = hand_fret(frets)
            return (hand if np.isfinite(hand) else None), box, tips
    return None, box, None


def save_debug(frame, box, current, tips, path):
    """Picture of what the tracker saw for one note."""
    debug = frame.copy()
    cv2.rectangle(debug, box[:2], box[2:], (255, 0, 0), 3)            # blue: hand search box
    for x, y in current.reshape(-1, 2):
        cv2.circle(debug, (int(x), int(y)), 14, (0, 255, 0), -1)      # green: tracked nut + fret 12
    if tips is not None:
        for x, y in tips.values():
            cv2.circle(debug, (int(x), int(y)), 10, (0, 0, 255), -1)  # red: fingertips
    cv2.imwrite(path, debug)


def video_to_tab(video_path, audio_path, nut, fret_12, debug_name=None):
    """Video + the two clicks (made on the first frame) -> one result per note.
    Each result: {"time", "note", "hand", "position"}. Positions go to render_tab."""
    fretboard = Fretboard(STANDARD_GUITAR)
    events = transcribe(audio_path)

    cap, rotation = open_video(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    note_at_frame = {round((e["start"] + SETTLE_SECONDS) * fps): e for e in events}

    ok, frame = cap.read()
    frame = upright(frame, rotation)
    clicks = np.array([[nut], [fret_12]], dtype=np.float32)

    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    features = pick_features(prev_gray, nut, fret_12, "both")
    original = features.copy()
    current = clicks                  # tracked nut + fret 12 for the current frame

    results = []
    previous = None
    frame_no = 0

    while True:
        # is this frame one of the notes?
        if frame_no in note_at_frame:
            event = note_at_frame[frame_no]
            tracked_nut, tracked_12 = current.reshape(-1, 2)
            hand, box, tips = find_hand(frame, tracked_nut, tracked_12)

            choice = choose_position(fretboard.positions_for(event["note"]), hand, previous)
            previous = choice
            results.append({"time": event["start"], "note": event["note"],
                            "hand": hand, "position": choice})

            if debug_name:
                save_debug(frame, box, current, tips,
                           f"outputs/debug_{debug_name}_note_{len(results)}.png")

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
            if 0.75 < scale < 1.3:
                current = cv2.transform(clicks, motion)
        prev_gray = gray

    cap.release()
    if len(results) != len(events):
        print(f"Warning: audio heard {len(events)} notes but only {len(results)} were placed")
    return results


def main():
    nut, fret_12 = click_two_points(first_frame(VIDEO_PATH))
    results = video_to_tab(VIDEO_PATH, AUDIO_PATH, nut, fret_12, debug_name=NAME)

    for r in results:
        where = f"hand at fret ~{r['hand']:.2f}" if r["hand"] is not None else "no hand, used fallback"
        print(f"{r['time']:5.2f}s  {r['note'].name()}: {where} -> {describe_position(r['position'])}")
    print()
    print("\n".join(render_tab([r["position"] for r in results])))


if __name__ == "__main__":
    main()
    