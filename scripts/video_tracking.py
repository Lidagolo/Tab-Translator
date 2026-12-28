"""
Tools for following the guitar through a video: turn phone videos upright, and pick
points on the headstock and body that are easy to track frame to frame.

Uses OpenCV: rotate() to turn frames upright, and goodFeaturesToTrack() to pick corner-like
points (tuning pegs, pickups, screws) inside a band along the guitar.
pipeline.py does the actual tracking (OpenCV optical flow)
"""

import sys
import cv2
import numpy as np

from scripts.video_hands import click_two_points

# For debugging with main() only (the app doesn't use these)
NAME = sys.argv[1] if len(sys.argv) > 1 else "melody_01"
MODE = sys.argv[2] if len(sys.argv) > 2 else "both" # "headstock" or "both"
VIDEO_PATH = f"assets/test_video/{NAME}_clean.mov"
OUT_PATH = f"outputs/track_guitar_{NAME}_{MODE}.mp4"


def upright(frame, rotation):
    """Turn a frame the right way up, using the rotation the phone saved in the video file."""
    if abs(rotation) == 180:
        return cv2.rotate(frame, cv2.ROTATE_180)
    if rotation in (90, -270):
        return cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
    if rotation in (-90, 270):
        return cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
    return frame


# min_points tracked: below this, don't trust the motion estimate
MIN_POINTS = 8


def region_mask(shape, nut, fret_12, t_start, t_end, half_width):
    """A black picture with a white band along the neck: where to look for points.
    Positions are measured along the neck, in nut-to-fret-12 lengths:
    0 = nut, 1 = fret 12, 2 = bridge, negative = headstock side.
    half_width is also a fraction of that length.
    """
    nut, fret_12 = np.array(nut, float), np.array(fret_12, float)
    along = fret_12 - nut
    length = np.linalg.norm(along)
    a = nut + t_start * along
    b = nut + t_end * along
    mask = np.zeros(shape[:2], dtype=np.uint8)
    cv2.line(mask, tuple(a.astype(int)), tuple(b.astype(int)), 255,
             thickness=max(1, int(2 * half_width * length)))
    return mask


def pick_features(gray, nut, fret_12, mode="both"):
    """Choose points along the guitar (headstock and body) that are easy to track"""
    regions = [("headstock", -0.6, -0.05, 0.25, 150)]
    if mode == "both":
        regions.append(("body", 1.4, 1.8, 0.12, 150))      # narrow: stay on the guitar

    found = []
    for name, t0, t1, half_width, quota in regions:
        mask = region_mask(gray.shape, nut, fret_12, t0, t1, half_width)
        pts = cv2.goodFeaturesToTrack(gray, maxCorners=quota, qualityLevel=0.01,
                                      minDistance=8, mask=mask)
        count = 0 if pts is None else len(pts)
        print(f"  {name}: {count} points")
        if pts is not None:
            found.append(pts)
    return np.concatenate(found)


def main():
    cap = cv2.VideoCapture(VIDEO_PATH)
    cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
    rotation = cap.get(cv2.CAP_PROP_ORIENTATION_META)
    fps = cap.get(cv2.CAP_PROP_FPS)

    ok, frame = cap.read()
    frame = upright(frame, rotation)
    nut, fret_12 = click_two_points(frame)
    clicks = np.array([[nut], [fret_12]], dtype=np.float32)

    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    print(f"Mode: {MODE}")
    features = pick_features(prev_gray, nut, fret_12, MODE)
    original = features.copy()          # where each feature was in the first frame

    h, w = frame.shape[:2]
    writer = cv2.VideoWriter(OUT_PATH, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    current_clicks = clicks
    frame_no = 0

    while True:
        for x, y in features.reshape(-1, 2):                     # tracked features: small yellow
            cv2.circle(frame, (int(x), int(y)), 3, (0, 255, 255), -1)
        for x, y in current_clicks.reshape(-1, 2):               # nut + fret 12: big green
            cv2.circle(frame, (int(x), int(y)), 12, (0, 255, 0), -1)
        writer.write(frame)

        ok, frame = cap.read()
        if not ok:
            break
        frame = upright(frame, rotation)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame_no += 1

        new, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, gray, features, None,
                                                  winSize=(21, 21), maxLevel=3)
        keep = status.ravel() == 1
        features, original = new[keep], original[keep]       # drop points we lost

        if len(features) < MIN_POINTS:
            print(f"frame {frame_no}: only {len(features)} points left, stopping")
            break

        motion, inliers = cv2.estimateAffinePartial2D(original, features,
                                                      method=cv2.RANSAC,
                                                      ransacReprojThreshold=3.0)
        if motion is not None:
            current_clicks = cv2.transform(clicks, motion)
        if frame_no % 30 == 0:
            scale = np.hypot(motion[0, 0], motion[1, 0]) if motion is not None else 0
            print(f"frame {frame_no}: {len(features)} points, {int(inliers.sum())} agree, scale {scale:.2f}")

        prev_gray = gray

    cap.release()
    writer.release()
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
