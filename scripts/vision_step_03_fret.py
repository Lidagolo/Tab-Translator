import math

# From vision_step_02_calibrate (guitar_s1f9_Fs3.jpg)
NUT = (866, 214)
FRET_12 = (442, 335)

# From vision_step_01_hands (same photo)
FINGERTIPS = {
    "thumb": (683, 276),
    "index": (674, 242),
    "middle": (678, 232),
    "ring": (681, 233),
    "pinky": (686, 242),
}


def fret_position(point):
    """How many frets from the nut a point is, as a decimal (e.g. 8.65)."""
    # direction of the neck: nut -> 12th fret
    vx, vy = FRET_12[0] - NUT[0], FRET_12[1] - NUT[1]
    # the point, relative to the nut
    px, py = point[0] - NUT[0], point[1] - NUT[1]
    # a) how far along the neck: 0 at the nut, 1 at fret 12
    t = (px * vx + py * vy) / (vx * vx + vy * vy)
    # b) fraction of the whole string (fret 12 is halfway)
    d = t / 2
    # c) invert the fret rule d = 1 - 2^(-n/12)
    return -12 * math.log2(1 - d)


for name, point in FINGERTIPS.items():
    n = fret_position(point)
    print(f"{name:6s} -> {n:5.2f}  (fret {math.ceil(n)})")
