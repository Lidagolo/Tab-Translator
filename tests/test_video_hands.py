"""Finding the fretting hand, for right- and left-handed players."""

import cv2

from scripts.video_hands import find_fingertips

PHOTO = "assets/test_images/guitar_s3f2_A3.jpg"   # a right-handed player


def whole(image):
    """A search box covering the whole picture."""
    h, w = image.shape[:2]
    return (0, 0, w, h)


def test_right_handed_player_fretting_hand_is_left():
    image = cv2.imread(PHOTO)
    assert find_fingertips(image, whole(image)) is not None
    assert find_fingertips(image, whole(image), "Right") is None


def test_mirrored_photo_looks_like_a_left_handed_player():
    image = cv2.flip(cv2.imread(PHOTO), 1)   # mirror left-right
    assert find_fingertips(image, whole(image), "Right") is not None
    assert find_fingertips(image, whole(image)) is None
    