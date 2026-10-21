"""Combine audio candidates with vision's hand position."""

FINGERS = ("index", "middle", "ring", "pinky")


def hand_fret(fingertip_frets):
    """Average fret position of the fingers (thumb excluded: it's behind the neck)."""
    values = [fingertip_frets[name] for name in FINGERS]
    return sum(values) / len(values)


def choose_position(candidates, hand_fret):
    """Pick the (string, fret) candidate whose fret is closest to the hand."""
    if not candidates:
        return None
    return min(candidates, key=lambda pos: abs(pos[1] - hand_fret))
