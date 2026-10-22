import math
import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

from fretvision.theory.fretboard import Fretboard
from fretvision.theory.note import Note
from fretvision.theory.tuning import STANDARD_GUITAR
from fretvision.tab import render_tab, describe_position
from fretvision.fusion import hand_fret, choose_position, fret_position

MODEL_PATH = "assets/models/hand_landmarker.task"
IMAGE_PATH = "assets/test_images/guitar_s3f2_A3.jpg"
NOTE = "A3"

FINGERTIPS = {4: "thumb", 8: "index", 12: "middle", 16: "ring", 20: "pinky"}


def find_fingertips(bgr):
    """Return {finger: (x, y)} in full-image pixels for the fretting hand, or None."""
    h, w = bgr.shape[:2]
    x0, x1 = int(0.35 * w), int(0.85 * w)
    y0, y1 = int(0.10 * h), int(0.80 * h)
    crop = bgr[y0:y1, x0:x1]
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        num_hands=2,
        min_hand_detection_confidence=0.2,
        min_hand_presence_confidence=0.2,
    )
    with vision.HandLandmarker.create_from_options(options) as landmarker:
        result = landmarker.detect(mp_image)

    for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
        if handedness[0].category_name == "Left":   # fretting hand (right-handed player)
            return {
                name: (int(x0 + landmarks[i].x * (x1 - x0)),
                       int(y0 + landmarks[i].y * (y1 - y0)))
                for i, name in FINGERTIPS.items()
            }
    return None


def click_two_points(bgr):
    """Show the image; return the first two clicks as (nut, fret_12)."""
    img = bgr.copy()
    clicks = []

    def on_mouse(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and len(clicks) < 2:
            clicks.append((x, y))
            cv2.circle(img, (x, y), 5, (0, 255, 0), -1)
            cv2.imshow("calibrate", img)

    cv2.imshow("calibrate", img)
    cv2.setMouseCallback("calibrate", on_mouse)
    print("Click the NUT, then the 12th FRET. Then press any key in the window.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    cv2.waitKey(1)

    if len(clicks) != 2:
        raise SystemExit(f"Need exactly 2 clicks, got {len(clicks)}")
    return clicks[0], clicks[1]


# def fret_position(point, nut, fret_12):
#     """How many frets from the nut a point is, as a decimal."""
#     vx, vy = fret_12[0] - nut[0], fret_12[1] - nut[1]
#     px, py = point[0] - nut[0], point[1] - nut[1]
#     t = (px * vx + py * vy) / (vx * vx + vy * vy)
#     return -12 * math.log2(1 - t / 2)


def main():
    bgr = cv2.imread(IMAGE_PATH)
    if bgr is None:
        raise FileNotFoundError(IMAGE_PATH)

    tips = find_fingertips(bgr)
    if tips is None:
        raise SystemExit("No fretting hand found")

    nut, fret_12 = click_two_points(bgr)

    frets = {name: fret_position(p, nut, fret_12) for name, p in tips.items()}
    hand = hand_fret(frets)

    candidates = Fretboard(STANDARD_GUITAR).positions_for(Note.from_name(NOTE))
    choice = choose_position(candidates, hand)

    print(f"\nHand at fret ~{hand:.2f}  (candidates: {candidates})")

    print(f"\nYou played:  {NOTE}")
    print(f"Where:       {describe_position(choice)}")
    print()
    print("\n".join(render_tab([choice])))

if __name__ == "__main__":
    main()
    