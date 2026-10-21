"""Name and explain chords from the notes being played."""

from fretvision.theory.interval import Interval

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


def pitch_name(note):
    """Note name without the octave: C3 -> 'C', F#3 -> 'F#'."""
    return note.name().rstrip("0123456789-")


def find_chord(notes):
    """Return (root note, chord type), or None if not a known chord."""
    pitch_classes = {n.pitch_class for n in notes}
    by_pitch = sorted(notes, key=lambda n: n.midi)   # lowest (bass) note first

    for root in by_pitch:
        pattern = frozenset((pc - root.pitch_class) % 12 for pc in pitch_classes)
        if pattern in CHORD_TYPES:
            return root, CHORD_TYPES[pattern]
    return None


def name_chord(notes):
    """E.g. [C3, E3, G3] -> 'C major'. Returns None if not a known chord."""
    found = find_chord(notes)
    if found is None:
        return None
    root, kind = found
    return f"{pitch_name(root)} {kind}"


def explain_chord(notes):
    """Each note's role in the chord, e.g. ['C: Root', 'E: Major Third', ...]."""
    found = find_chord(notes)
    if found is None:
        return []
    root, _ = found

    # one note per distance above the root (C3 and C4 are both "Root")
    by_interval = {}
    for n in notes:
        semitones = (n.pitch_class - root.pitch_class) % 12
        by_interval.setdefault(semitones, n)

    lines = []
    for semitones in sorted(by_interval):
        label = "Root" if semitones == 0 else Interval(semitones).name()
        lines.append(f"{pitch_name(by_interval[semitones])}: {label}")
    return lines
