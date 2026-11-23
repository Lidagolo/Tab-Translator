import os
import sys
import cv2
import numpy as np

from fretvision.fusion import fret_position, string_position, GUITAR_SPREAD
from scripts.vision_step_04_combine import find_fingertips, click_two_points

IMAGE_PATH = sys.argv[1] if len(sys.argv) > 1 else "assets/test_images/guitar_s1f9_Fs3.jpg"
LABELS = ["E", "A", "D", "G", "B", "e"]


def string_point(nut, fret_12, k, t, num_strings=6, spread=GUITAR_SPREAD):
    """Pixel location of string k at position t along the neck (reverse of string_position)."""
    nut, fret_12 = np.array(nut, float), np.array(fret_12, float)
    along = fret_12 - nut
    length = np.linalg.norm(along)
    u = along / length
    n = np.array([-u[1], u[0]])                                   # across, towards low E
    width = (spread[0] + (spread[1] - spread[0]) * t / 2) * length
    across = width * (0.5 - k / (num_strings - 1))
    return nut + t * along + across * n


def main():
    img = cv2.imread(IMAGE_PATH)
    if img is None:
        raise FileNotFoundError(IMAGE_PATH)

    tips = find_fingertips(img)
    if tips is None:
        raise SystemExit("No fretting hand found")
    nut, fret_12 = click_two_points(img)

    # where the math thinks the strings are: thin lines from the nut to ~fret 22
    for k in range(6):
        a = string_point(nut, fret_12, k, 0.0)
        b = string_point(nut, fret_12, k, 1.5)
        cv2.line(img, tuple(a.astype(int)), tuple(b.astype(int)), (255, 255, 0), 1)

    # each fingertip: fret (along) and string (across)
    print(f"\n{IMAGE_PATH}")
    for finger, p in tips.items():
        f = fret_position(p, nut, fret_12)
        s = string_position(p, nut, fret_12)
        nearest = LABELS[min(5, max(0, round(s)))]
        print(f"  {finger:6s}  fret {f:5.2f}   string {s:5.2f}  (nearest: {nearest})")
        cv2.circle(img, p, 6, (0, 0, 255), -1)

    os.makedirs("outputs", exist_ok=True)
    out = f"outputs/strings_{os.path.basename(IMAGE_PATH)}.png"
    cv2.imwrite(out, img)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
    