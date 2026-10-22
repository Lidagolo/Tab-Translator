"""Combine audio candidates with vision's hand position."""

FINGERS = ("index", "middle", "ring", "pinky")


def hand_fret(fingertip_frets):
    """Average fret position of the fingers (thumb excluded: it's behind the neck)."""
    values = [fingertip_frets[name] for name in FINGERS]
    return sum(values) / len(values)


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
