"""Put a chord name on each "several notes together" stretch."""

import sys
from collections import Counter

from fretvision.theory.note import Note
from fretvision.theory.chord import CHORD_TYPES, pitch_name
from scripts.audio_chord_stretches import (
    raw_events, sounding, multi_stretches, STEP, MIN_DURATION)

# used for initial testing, only called by main()
AUDIO_PATH = sys.argv[1] if len(sys.argv) > 1 else "assets/test_video/mixed_01.wav"

KEEP_SHARE = 0.15   # keep a note if it rang for at least 15% of the stretch
SHAPES = {**CHORD_TYPES, frozenset({0, 7}): "5"}    # chord.py's shapes + power chord


def time_per_class(events, start, end):
    """How many seconds each note letter rang during the stretch"""
    seconds = Counter()
    t = start
    while t <= end + 1e-9:
        for name in sounding(events, t):
            seconds[name] += STEP
        t = round(t + STEP, 2)
    return seconds


def lowest_note(events, name, start, end):
    """The lowest real Note with this letter heard during the stretch (for bass note)"""
    midis = [e["note"].midi for e in events
             if e["start"] <= end and e["end"] > start
             and e["duration"] >= MIN_DURATION
             and pitch_name(e["note"]) == name]
    return Note(min(midis))


def best_chord(notes):
    """Biggest known chord shape found inside the notes. 
    Extra notes are allowed: dont stop chord from being found.
    Returns (name, extra notes), or (None, notes) if no shape fits. Tries every note as root!"""
    classes = {n.pitch_class for n in notes}
    best = None # (size, root, kind, shape)
    for root in sorted(notes, key=lambda n: n.midi):    # bass note tried first (wins ties)
        pattern = {(pc - root.pitch_class) % 12 for pc in classes}
        for shape, kind in SHAPES.items():
            if shape <= pattern and (best is None or len(shape) > best[0]):
                best = (len(shape), root, kind, shape)
    if best is None:
        return None, notes
    _, root, kind, shape = best
    extras = [n for n in notes if (n.pitch_class - root.pitch_class) % 12 not in shape]
    return f"{pitch_name(root)}{kind}", extras


def main():
    events = raw_events(AUDIO_PATH)
    print(f"\n{AUDIO_PATH}: naming each 'several notes' stretch\n")

    for start, end, _ in multi_stretches(events):
        length = end - start + STEP
        seconds = time_per_class(events, start, end)
        kept = [n for n, s in seconds.items() if s >= KEEP_SHARE * length - 1e-9]
        notes = sorted((lowest_note(events, n, start, end) for n in kept),
                       key=lambda n: n.midi)
        name, extras = best_chord(notes)

        print(f"{start:5.1f}-{end:5.1f}s")
        print("   rang:  " + "  ".join(f"{n} {s:.1f}s" for n, s in seconds.most_common()))
        print("   kept:  " + " ".join(n.name() for n in notes))
        if name:
            extra = f"   (extra: {' '.join(n.name() for n in extras)})" if extras else ""
            print(f"   name:  {name}{extra}")
        else:
            print(f"   name:  {' + '.join(pitch_name(n) for n in notes)}  (not a known chord)")
        print()


if __name__ == "__main__":
    main()