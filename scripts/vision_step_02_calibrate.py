import cv2

IMAGE_PATH = "assets/test_images/guitar_s2f4_Fs3.png"

img = cv2.imread(IMAGE_PATH)
if img is None:
    raise FileNotFoundError(IMAGE_PATH)

clicks = []


def on_mouse(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        clicks.append((x, y))
        print(f"Click {len(clicks)}: ({x}, {y})")
        cv2.circle(img, (x, y), 5, (0, 255, 0), -1)
        cv2.imshow("calibrate", img)


cv2.imshow("calibrate", img)
cv2.setMouseCallback("calibrate", on_mouse)
print("Click the NUT, then the 12th FRET. Press any key in the image window when done.")
cv2.waitKey(0)
cv2.destroyAllWindows()
cv2.waitKey(1)

print("Points:", clicks)
