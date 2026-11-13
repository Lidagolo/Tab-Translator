import cv2
import numpy as np

from scripts.vision_step_04_combine import click_two_points
from scripts.vision_step_05_frames import VIDEO_PATH

OUT_PATH = "outputs/track_two_points.mp4"


def upright(frame, rotation):
    """Apply the file's rotation note (same rules as grab_frame in step 05)."""
    if abs(rotation) == 180:
        return cv2.rotate(frame, cv2.ROTATE_180)
    if rotation in (90, -270):
        return cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
    if rotation in (-90, 270):
        return cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
    return frame


def main():
    cap = cv2.VideoCapture(VIDEO_PATH)
    cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
    rotation = cap.get(cv2.CAP_PROP_ORIENTATION_META)
    fps = cap.get(cv2.CAP_PROP_FPS)

    # First frame: you click the nut and fret 12 once
    ok, frame = cap.read()
    frame = upright(frame, rotation)
    nut, fret_12 = click_two_points(frame)

    h, w = frame.shape[:2]
    writer = cv2.VideoWriter(OUT_PATH, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    points = np.array([[nut], [fret_12]], dtype=np.float32)   # shape (2, 1, 2)
    lost = [False, False]
    frame_no = 0

    while True:
        # draw the current positions: green = tracking, red = tracker unsure
        for (x, y), is_lost in zip(points.reshape(-1, 2), lost):
            color = (0, 0, 255) if is_lost else (0, 255, 0)
            cv2.circle(frame, (int(x), int(y)), 12, color, -1)
        writer.write(frame)

        ok, frame = cap.read()
        if not ok:
            break
        frame = upright(frame, rotation)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame_no += 1

        new_points, status, _ = cv2.calcOpticalFlowPyrLK(
            prev_gray, gray, points, None, winSize=(31, 31), maxLevel=3
        )
        lost = [s == 0 for s in status.ravel()]
        for name, is_lost in zip(("nut", "fret 12"), lost):
            if is_lost:
                print(f"frame {frame_no}: tracker unsure about {name}")

        points = new_points
        prev_gray = gray

    cap.release()
    writer.release()
    print(f"Saved {OUT_PATH} ({frame_no + 1} frames)")


if __name__ == "__main__":
    main()
