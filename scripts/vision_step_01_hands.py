import os
import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

MODEL_PATH = "assets/models/hand_landmarker.task"
IMAGE_PATH = "assets/test_images/hand_test_02_curled.png"
OUT_PATH = "outputs/debug_hands_02.png"

# configure and create landmarker
options = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    num_hands=2,
)

# load and convert image
bgr = cv2.imread(IMAGE_PATH)
if bgr is None:
    raise FileNotFoundError(IMAGE_PATH)

rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

# detect and draw
FINGERTIPS = {4: "thumb", 8: "index", 12: "middle", 16: "ring", 20: "pinky"}
h, w = bgr.shape[:2]

with vision.HandLandmarker.create_from_options(options) as landmarker:
    result = landmarker.detect(mp_image)

print(f"Found {len(result.hand_landmarks)} hand(s)")

for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
    label = handedness[0].category_name
    score = handedness[0].score
    print(f"\n{label} hand (confidence {score:.2f})")

    for idx, name in FINGERTIPS.items():
        lm = landmarks[idx]
        x, y = int(lm.x * w), int(lm.y * h)
        print(f"  {name:6s} -> ({x}, {y})")
        cv2.circle(bgr, (x, y), 8, (0, 0, 255), -1)
        cv2.putText(bgr, f"{label[0]}{name[0]}", (x + 10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

os.makedirs("outputs", exist_ok=True)
cv2.imwrite(OUT_PATH, bgr)
print(f"\nSaved {OUT_PATH}")
