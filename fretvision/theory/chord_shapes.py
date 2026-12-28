"""Common guitar chord shapes, so a chord name can become a full tab column
Where on the neck was the chord most likely played? Pick shape closest to hand
"""

# Frets for strings 0 (low E) ... 5 (high e). None = string not played.
OPEN = {
    "E":  (0, 2, 2, 1, 0, 0),
    "Em": (0, 2, 2, 0, 0, 0),
    "E5": (0, 2, 2, None, None, None),
    "A":  (None, 0, 2, 2, 2, 0),
    "Am": (None, 0, 2, 2, 1, 0),
    "A5": (None, 0, 2, 2, None, None),
    "D":  (None, None, 0, 2, 3, 2),
    "Dm": (None, None, 0, 2, 3, 1),
    "C":  (None, 3, 2, 0, 1, 0),
    "G":  (3, 2, 0, 0, 0, 3),
}

# Barre shapes that slide up the neck. Frets are relative to the root's fret.
# root on E
E_SHAPE = {
    "":   (0, 2, 2, 1, 0, 0),
    "m":  (0, 2, 2, 0, 0, 0),
    "5":  (0, 2, 2, None, None, None),
    "7":  (0, 2, 0, 1, 0, 0),
    "m7": (0, 2, 0, 0, 0, 0),
}
# root on the A string
A_SHAPE = {
    "":   (None, 0, 2, 2, 2, 0),
    "m":  (None, 0, 2, 2, 1, 0),
    "5":  (None, 0, 2, 2, None, None),
    "7":  (None, 0, 2, 0, 2, 0),
    "m7": (None, 0, 2, 0, 1, 0),
}

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
LOW_E, A = 4, 9 # pitch class of each barre shape's root string


def split_name(name):
    """'C#m7' -> ('C#', 'm7')"""
    root = name[:2] if name[1:2] == "#" else name[:1]
    return root, name[len(root):]


def voicings(name):
    """Every shape we know for this chord: open first, then barre"""
    root, kind = split_name(name)
    if root not in NOTE_NAMES:
        return []
    found = [OPEN[name]] if name in OPEN else []
    for shapes, string_root in [(E_SHAPE, LOW_E), (A_SHAPE, A)]:
        if kind in shapes:
            fret = (NOTE_NAMES.index(root) - string_root) % 12   # where the root is on that string
            shape = tuple(None if f is None else f + fret for f in shapes[kind])
            if shape not in found:
                found.append(shape)
    return found


def position(shape):
    """Average fret of the fretted (non-open) strings: roughly where the hand is"""
    fretted = [f for f in shape if f]
    return sum(fretted) / len(fretted) if fretted else 0


def chord_voicing(name, hand=None):
    """The shape closest to the hand, as (string, fret) pairs. None if unknown."""
    options = voicings(name)
    if not options:
        return None
    target = hand if hand is not None else 0
    best = min(options, key=lambda shape: abs(position(shape) - target))
    return [(s, f) for s, f in enumerate(best) if f is not None]
