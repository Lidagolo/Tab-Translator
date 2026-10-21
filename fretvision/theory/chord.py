"""Name chords from the notes being played."""

# Semitones above the root -> chord type. This table IS the music theory.
CHORD_TYPES = {
    frozenset({0, 4, 7}): "major",
    frozenset({0, 3, 7}): "minor",
    frozenset({0, 3, 6}): "diminished",
    frozenset({0, 4, 8}): "augmented",
    frozenset({0, 2, 7}): "sus2",
    frozenset({0, 5, 7}): "sus4",
    frozenset({0, 4, 7, 10}): "dominant 7th",
    frozenset({0, 4, 7, 11}): "major 7th",
    frozenset({0, 3, 7, 10}): "minor 7th",
}


def name_chord(notes):
    """E.g. [C3, E3, G3] -> 'C major'. Returns None if not a known chord."""
    pitch_classes = {n.pitch_class for n in notes}
    by_pitch = sorted(notes, key=lambda n: n.midi)   # lowest (bass) note first

    for root in by_pitch:
        pattern = frozenset((pc - root.pitch_class) % 12 for pc in pitch_classes)
        if pattern in CHORD_TYPES:
            root_name = root.name().rstrip("0123456789-")   # "C3" -> "C"
            return f"{root_name} {CHORD_TYPES[pattern]}"
    return None
