"""Combine audio candidates with vision's hand position."""

import math
import statistics


FINGERS = ("index", "middle", "ring", "pinky")

def fret_position(point, nut, fret_12):
    """How many frets from the nut a pixel point is, as a decimal (e.g. 8.65)."""
    vx, vy = fret_12[0] - nut[0], fret_12[1] - nut[1]
    px, py = point[0] - nut[0], point[1] - nut[1]
    t = (px * vx + py * vy) / (vx * vx + vy * vy) # 0 at nut, 1 at fret 12
    
    if t >= 2:                      # at or past the bridge: not on the fretboard
        return float("inf")
    
    return -12 * math.log2(1 - t / 2)

def hand_fret(fingertip_frets):
    """Median fret of the fingers (thumb excluded: it's behind the neck).

    Median, not mean: MediaPipe sometimes guesses a hidden fingertip far off
    (e.g. on the headstock), and one wild value barely moves the median.
    """
    return statistics.median(fingertip_frets[name] for name in FINGERS)


def choose_position(candidates, hand_fret=None, previous=None):
    """Pick the (string, fret) candidate closest to a target fret.
    Target: the hand's fret if seen; otherwise the previous note's fret;
    otherwise 0 (prefer the lowest fret). Ties go to the lower fret.
    """
    if not candidates:
        return None

    if hand_fret is not None:
        target = hand_fret
    elif previous is not None:
        target = previous[1]
    else:
        target = 0

    return min(candidates, key=lambda pos: (abs(pos[1] - target), pos[1]))


