import os
import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

MODEL_PATH = "assets/models/hand_landmarker.task"
IMAGE_PATH = "assets/test_images/guitar_s1f9_Fs3.jpg"
OUT_PATH = "outputs/debug_guitar_s1f9.png"

# configure and create landmarker
options = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    num_hands=2,
    min_hand_detection_confidence=0.2,
    min_hand_presence_confidence=0.2,
)

# load image
bgr = cv2.imread(IMAGE_PATH)
if bgr is None:
    raise FileNotFoundError(IMAGE_PATH)

h, w = bgr.shape[:2]
print(f"Image size: {w} x {h}")

# NEW: crop to the fretting-hand region (as fractions of the image)
x0, x1 = int(0.35 * w), int(0.85 * w)
y0, y1 = int(0.10 * h), int(0.80 * h)
crop = bgr[y0:y1, x0:x1]
crop_w, crop_h = x1 - x0, y1 - y0
print(f"Crop: x {x0}-{x1}, y {y0}-{y1}")

# convert the CROP (not the full image) for MediaPipe
rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

# detect
with vision.HandLandmarker.create_from_options(options) as landmarker:
    result = landmarker.detect(mp_image)

print(f"Found {len(result.hand_landmarks)} hand(s)")

# NEW: draw the crop box so we can see what MediaPipe looked at
cv2.rectangle(bgr, (x0, y0), (x1, y1), (0, 255, 0), 2)

FINGERTIPS = {4: "thumb", 8: "index", 12: "middle", 16: "ring", 20: "pinky"}

for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
    label = handedness[0].category_name
    score = handedness[0].score
    print(f"\n{label} hand (confidence {score:.2f})")

    for idx, name in FINGERTIPS.items():
        lm = landmarks[idx]
        # NEW: landmarks are fractions of the CROP, so convert back
        # to full-image pixels by scaling to crop size + adding offset
        x = int(x0 + lm.x * crop_w)
        y = int(y0 + lm.y * crop_h)
        print(f"  {name:6s} -> ({x}, {y})")
        cv2.circle(bgr, (x, y), 8, (0, 0, 255), -1)
        cv2.putText(bgr, f"{label[0]}{name[0]}", (x + 10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

os.makedirs("outputs", exist_ok=True)
cv2.imwrite(OUT_PATH, bgr)
print(f"\nSaved {OUT_PATH}")
