import cv2
import numpy as np

from scripts.vision_step_04_combine import click_two_points
from scripts.vision_step_05_frames import VIDEO_PATH
from scripts.vision_step_08_track_points import upright

OUT_PATH = "outputs/track_guitar.mp4"
MIN_POINTS = 8   # below this, don't trust the motion estimate


def neck_mask(shape, nut, fret_12):
    """White band around the neck + headstock, built from the two clicks."""
    nut, fret_12 = np.array(nut, float), np.array(fret_12, float)
    v = nut - fret_12                                  # direction toward the headstock
    length = np.linalg.norm(v)
    start = fret_12 - 0.15 * v                          # a little past fret 12
    end = nut + 0.45 * v                                # well into the headstock
    mask = np.zeros(shape[:2], dtype=np.uint8)
    cv2.line(mask, tuple(start.astype(int)), tuple(end.astype(int)), 255,
             thickness=int(0.3 * length))
    return mask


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
    mask = neck_mask(frame.shape, nut, fret_12)
    features = cv2.goodFeaturesToTrack(prev_gray, maxCorners=300, qualityLevel=0.01,
                                       minDistance=8, mask=mask)
    original = features.copy()          # where each feature was in the first frame
    print(f"Tracking {len(features)} points on the guitar")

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

        # one motion of the whole guitar: first frame -> now (RANSAC ignores outliers)
        motion, inliers = cv2.estimateAffinePartial2D(original, features,
                                                      method=cv2.RANSAC,
                                                      ransacReprojThreshold=3.0)
        if motion is not None:
            current_clicks = cv2.transform(clicks, motion)
        if frame_no % 30 == 0:
            print(f"frame {frame_no}: {len(features)} points, {int(inliers.sum())} agree")

        prev_gray = gray

    cap.release()
    writer.release()
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
