import os
import cv2

from scripts.audio_step_04_transcribe import transcribe
from scripts.vision_step_04_combine import find_fingertips
from scripts.vision_step_05_frames import grab_frame, VIDEO_PATH, AUDIO_PATH, SETTLE_SECONDS

OUT_DIR = "outputs/hands_video"


def main():
    events = transcribe(AUDIO_PATH)
    os.makedirs(OUT_DIR, exist_ok=True)

    for i, e in enumerate(events, start=1):
        frame = grab_frame(VIDEO_PATH, e["start"] + SETTLE_SECONDS)
        tips = find_fingertips(frame)

        name = e["note"].name()
        if tips is None:
            print(f"Note {i} ({name}): no fretting hand found")
            continue

        print(f"Note {i} ({name}): found hand")
        for finger, (x, y) in tips.items():
            cv2.circle(frame, (x, y), 10, (0, 0, 255), -1)
        cv2.imwrite(f"{OUT_DIR}/note_{i}_{name}.png", frame)


if __name__ == "__main__":
    main()
