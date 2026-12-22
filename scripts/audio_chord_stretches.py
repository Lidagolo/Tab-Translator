import sys
from basic_pitch.inference import predict

from fretvision.theory.note import Note
from fretvision.theory.chord import name_chord
from scripts.audio_transcribe import ONNX_MODEL_PATH
from scripts.audio_chord_settings import ONSET_THRESHOLD, FRAME_THRESHOLD

AUDIO_PATH = sys.argv[1] if len(sys.argv) > 1 else "assets/test_audio/chord_E.wav"
WINDOW_SEC = 0.08   # a note starting within this of a group's first note joins that group


def raw_events(path):
    """All notes basic-pitch hears (chord-path thresholds), sorted by start time."""
    _, _, events = predict(path, model_or_model_path=str(ONNX_MODEL_PATH),
                           onset_threshold=ONSET_THRESHOLD,
                           frame_threshold=FRAME_THRESHOLD)
    notes = [{"note": Note(int(midi)), "start": start, "end": end,
        "duration": end - start, "velocity": velocity}
        for start, end, midi, velocity, _bends in events]
    return sorted(notes, key=lambda e: e["start"])


def group_by_onset(events, window=WINDOW_SEC):
    """Split time-sorted events into groups of notes that start together."""
    groups = []
    for e in events:
        if groups and e["start"] - groups[-1][0]["start"] <= window:
            groups[-1].append(e)          # close to this group's first note: join it
        else:
            groups.append([e])            # too far: start a new group
    return groups

MIN_DURATION = 0.15   # notes shorter than this are ignored (guess: junk is short)
HARMONICS = {12, 19, 24, 28, 31, 34, 36}   # 2nd-8th harmonics, in semitones above the note played
STEP = 0.1            # look at what's sounding every 0.1 s
REL_FLOOR = 0.4   # ignore notes quieter than 40% of the loudest note ringing at that moment
MIN_MULTI = 0.3   # 2+ classes for at least this long = several notes played together
MAX_GAP = 0.2   # a dip this short doesn't split a stretch in two
MIN_VELOCITY = 0.33   # absolute floor: anything quieter is background noise, even in silence


def sounding(events, t, min_duration=MIN_DURATION):
    """Pitch-class names ringing at time t, ignoring short, faint, and harmonic notes."""
    ringing = [e for e in events
            if e["start"] <= t < e["end"] and e["duration"] >= min_duration]
    if not ringing:
        return []

    loudest = max(e["velocity"] for e in ringing)
    ringing = [e for e in ringing if e["velocity"] >= REL_FLOOR * loudest]

    real = [e for e in ringing
            if not any(e["note"].midi - other["note"].midi in HARMONICS
                       and e["velocity"] < other["velocity"]
                       for other in ringing)]

    return sorted({e["note"].name().rstrip("0123456789-") for e in real})


def multi_stretches(events):
    """Find stretches where 2+ pitch classes ring together for at least MIN_MULTI s."""
    if not events:
        return []
    last_end = max(e["end"] for e in events)
    stretches = []   # each one: [start, end, set of classes]
    t = 0.0
    while t < last_end:
        classes = sounding(events, t)
        if len(classes) >= 2:
            close_to_previous = stretches and t - stretches[-1][1] <= MAX_GAP + STEP + 1e-9
            if close_to_previous:
                stretches[-1][1] = t
                stretches[-1][2].update(classes)
            else:
                stretches.append([t, t, set(classes)])
        t = round(t + STEP, 2)
    return [(s, e, sorted(c)) for s, e, c in stretches if e - s + STEP >= MIN_MULTI]


def main():
    events = raw_events(AUDIO_PATH)
    print(f"\n{AUDIO_PATH}: what is sounding every {STEP} s "
          f"(notes shorter than {MIN_DURATION} s ignored)\n")
    t = 0.0
    last_end = max(e["end"] for e in events)
    while t < last_end:
        names = sounding(events, t)
        if names:
            print(f"{t:5.1f}s  {len(names)}  {' '.join(names)}")
        t += STEP

    print("\nSeveral notes together:")
    for start, end, classes in multi_stretches(events):
        print(f"  {start:5.1f}-{end:5.1f}s  {' '.join(classes)}")


if __name__ == "__main__":
    main()
