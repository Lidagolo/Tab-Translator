import os
import cv2

from scripts.audio_step_04_transcribe import transcribe

VIDEO_PATH = "assets/test_video/melody_01_clean.mov"
AUDIO_PATH = "assets/test_video/melody_01.wav"
OUT_DIR = "outputs/frames"
SETTLE_SECONDS = 0.2   # grab the frame a bit after the note starts

def grab_frame(video_path, seconds):
    """Return the video frame at the given time (in seconds), the right way up, or None."""
    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)          # we handle rotation ourselves
    rotation = cap.get(cv2.CAP_PROP_ORIENTATION_META)  # the file's rotation note, in degrees
    cap.set(cv2.CAP_PROP_POS_MSEC, seconds * 1000)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return None

    print(f"  (rotation note in file: {rotation})")
    if abs(rotation) == 180:
        frame = cv2.rotate(frame, cv2.ROTATE_180)
    elif rotation in (90, -270):
        frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
    elif rotation in (-90, 270):
        frame = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
    return frame

def main():
    events = transcribe(AUDIO_PATH)
    os.makedirs(OUT_DIR, exist_ok=True)

    for i, e in enumerate(events, start=1):
        t = e["start"] + SETTLE_SECONDS
        frame = grab_frame(VIDEO_PATH, t)
        if frame is None:
            print(f"Note {i}: no frame at {t:.2f}s")
            continue
        path = f"{OUT_DIR}/note_{i}_{e['note'].name()}.png"
        cv2.imwrite(path, frame)
        print(f"Note {i}: {e['note'].name()} at {t:.2f}s -> {path}")


if __name__ == "__main__":
    main()
