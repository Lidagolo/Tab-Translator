import sys
import cv2
import numpy as np

from fretvision.fusion import fret_position, hand_fret, choose_position
from fretvision.tab import render_tab, describe_position
from fretvision.theory.chord import pitch_name
from fretvision.theory.chord_shapes import chord_voicing
from fretvision.theory.fretboard import Fretboard
from fretvision.theory.tuning import STANDARD_GUITAR
from scripts.audio_transcribe import transcribe, listen_grid
from scripts.audio_chord_stretches import raw_events, multi_stretches, STEP, MIN_DURATION
from scripts.audio_chord_names import time_per_class, lowest_note, best_chord, KEEP_SHARE
from scripts.video_hands import find_fingertips, click_two_points, neck_box
from scripts.video_tracking import pick_features, upright, MIN_POINTS

NAME = sys.argv[1] if len(sys.argv) > 1 else "melody_01"
VIDEO_PATH = f"assets/test_video/{NAME}_clean.mov"
AUDIO_PATH = f"assets/test_video/{NAME}.wav"

HAND_BOXES = [(-0.1, 1.5), (-0.1, 0.8), (0.6, 1.5)]   # whole neck, lower half, upper half
SETTLE_SECONDS = 0.2   # look at the frame a bit after the note starts, once the fingers have landed
CHORD_MARGIN = 0.2   # a single note starting this soon before a chord is part of the strum
BASS_LEAD = 0.4      # a quick hit of a chord note this soon before the chord is the strum's first string
QUICK_HIT = 0.25     # "quick": basic-pitch splits that first string into a short piece + the rest
RING_GAP = 0.2       # a chord note heard again this soon after the chord is it still ringing
FADE_GAP = 0.8       # a later stretch this soon after, with only the chord's notes, is it fading

def open_video(video_path):
    """Open the video without auto-rotation; return it plus its rotation."""
    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
    rotation = cap.get(cv2.CAP_PROP_ORIENTATION_META)
    return cap, rotation


def first_frame(video_path):
    """The first frame, upright. The user clicks the nut and fret 12 on this."""
    cap, rotation = open_video(video_path)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise ValueError(f"could not read a frame from {video_path}")
    return upright(frame, rotation)


def find_hand(frame, nut, fret_12, fretting_hand="Left"):
    """Which fret the fretting hand is at (or None), plus the box and fingertips used."""
    for t0, t1 in HAND_BOXES:
        box = neck_box(frame.shape, nut, fret_12, t0, t1)
        tips = find_fingertips(frame, box, fretting_hand)
        if tips is not None:
            frets = {f: fret_position(p, nut, fret_12) for f, p in tips.items()}
            hand = hand_fret(frets)
            return (hand if np.isfinite(hand) else None), box, tips
    return None, box, None


def save_debug(frame, box, current, tips, path):
    """Picture of what the tracker saw for one note."""
    debug = frame.copy()
    cv2.rectangle(debug, box[:2], box[2:], (255, 0, 0), 3)            # blue: hand search box
    for x, y in current.reshape(-1, 2):
        cv2.circle(debug, (int(x), int(y)), 14, (0, 255, 0), -1)      # green: tracked nut + fret 12
    if tips is not None:
        for x, y in tips.values():
            cv2.circle(debug, (int(x), int(y)), 10, (0, 0, 255), -1)  # red: fingertips
    cv2.imwrite(path, debug)


def strongest_note(events, name, start, end):
    """The octave of this letter that rang longest in the stretch (used to place it)."""
    candidates = [e for e in events
                  if e["start"] <= end and e["end"] > start
                  and e["duration"] >= MIN_DURATION and pitch_name(e["note"]) == name]
    best = max(candidates, key=lambda e: min(e["end"], end) - max(e["start"], start))
    return best["note"]


def find_chords(audio_path, grid=None):
    """Chord moments (steps 08 + 09): [{"start", "end", "name", "play"}].
    "name" is e.g. "Am", or None if the notes aren't a known chord.
    "play" is the notes to place one by one if there's no chord shape."""
    events = raw_events(audio_path, grid)
    chords = []
    for start, end, _ in multi_stretches(events):
        length = end - start + STEP
        seconds = time_per_class(events, start, end)
        kept = [n for n, s in seconds.items() if s >= KEEP_SHARE * length - 1e-9]
        bass_first = sorted((lowest_note(events, n, start, end) for n in kept),
                            key=lambda n: n.midi)
        name, _extras = best_chord(bass_first)
        play = sorted((strongest_note(events, n, start, end) for n in kept),
                      key=lambda n: n.midi)
        chord = {"start": start, "end": end, "name": name, "play": play}
        if chords and is_fading(chord, chords[-1]):
            chords[-1]["end"] = end      # same chord still ringing: make it longer, don't add it again
        else:
            chords.append(chord)
    return chords


def classes(chord):
    """The letter names in a chord, without octaves: {"E", "G", "B"}."""
    return {pitch_name(n) for n in chord["play"]}


def is_fading(chord, before):
    """True if this stretch is just the chord before it fading out (only its notes, right after it)."""
    return chord["start"] - before["end"] <= FADE_GAP and classes(chord) <= classes(before)


def place_notes(notes, fretboard, hand, previous):
    """Fallback: put each note near the hand, each on a different string."""
    used, placed = set(), []
    for note in notes:
        options = [p for p in fretboard.positions_for(note) if p[0] not in used]
        if options:
            p = choose_position(options, hand, previous)
            placed.append(p)
            used.add(p[0])
    return placed


def part_of_chord(e, chord):
    """True if this single note is really part of the chord's strum, not its own note."""
    if chord["start"] - CHORD_MARGIN <= e["start"] <= chord["end"]:
        return True
    in_chord = pitch_name(e["note"]) in classes(chord)
    # the first string of a strum is often heard as a short separate note a moment early
    early = chord["start"] - BASS_LEAD <= e["start"] < chord["start"]
    # a string can also be heard again just after the chord, as it rings on
    ringing = chord["end"] < e["start"] <= chord["end"] + RING_GAP
    return in_chord and ((early and e["duration"] <= QUICK_HIT) or ringing)


def listen(audio_path):
    """The audio half on its own: everything played, in time order.
    Each item: {"kind": "note", "start", "note"} or {"kind": "chord", "start", "end", "name", "play"}."""
    # chords first, then single notes that aren't part of a chord
    grid = listen_grid(audio_path)   # run basic-pitch's model once; both halves read this grid
    chords = find_chords(audio_path, grid)
    singles = [e for e in transcribe(audio_path, grid)
               if not any(part_of_chord(e, c) for c in chords)]
    items = ([{"kind": "note", "start": e["start"], "note": e["note"]} for e in singles]
             + [{"kind": "chord", **c} for c in chords])
    items.sort(key=lambda i: i["start"])
    return items


def label_of(item):
    """What to call an item: 'E3' for a note, 'Am' for a chord, 'A + C#' for notes that aren't a known chord."""
    if item["kind"] == "note":
        return item["note"].name()
    return item["name"] or " + ".join(pitch_name(n) for n in item["play"])


def video_to_tab(video_path, audio_path, nut, fret_12, debug_name=None, warnings=None,
                 left_handed=False):
    """Video + the two clicks (made on the first frame) -> one result per note or chord.
    Each result: {"time", "kind" ("note"/"chord"), "label", "hand", "positions"}.
    Pass a list as `warnings` to get back problems worth telling the user about.
    left_handed=True looks for the player's right hand on the neck instead of the left."""
    fretboard = Fretboard(STANDARD_GUITAR)
    fretting_hand = "Right" if left_handed else "Left"
    warned = set()

    def warn(key, text):
        """Note a problem once (the first time it happens)."""
        if key not in warned:
            warned.add(key)
            if warnings is not None:
                warnings.append(text)

    # 1. listen: what was played, and when
    items = listen(audio_path)
    if not items:
        warn("silent", "No notes were heard in this video. Check that it has sound and the guitar is loud enough.")

    cap, rotation = open_video(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    items_at_frame = {}
    for item in items:
        frame_no = round((item["start"] + SETTLE_SECONDS) * fps)
        items_at_frame.setdefault(frame_no, []).append(item)

    ok, frame = cap.read()
    frame = upright(frame, rotation)
    height, width = frame.shape[:2]
    clicks = np.array([[nut], [fret_12]], dtype=np.float32)

    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    current = clicks                  # tracked nut + fret 12 for the current frame
    tracking = True                   # False once the guitar is lost: keep the last position
    try:
        features = pick_features(prev_gray, nut, fret_12, "both")
        original = features.copy()
    except ValueError:                # no trackable points at all near the clicks
        tracking = False
        warn("no-points", "Couldn't find the guitar near your clicks, so it wasn't followed. "
                          "Check that you clicked the nut and the 12th fret.")

    results = []
    previous = None

    def place(frame, frame_items):
        """Find the hand in this frame and choose string + fret for everything played here."""
        nonlocal previous
        tracked_nut, tracked_12 = current.reshape(-1, 2)
        hand, box, tips = find_hand(frame, tracked_nut, tracked_12, fretting_hand)

        for item in frame_items:
            if item["kind"] == "note":
                positions = [choose_position(fretboard.positions_for(item["note"]), hand, previous)]
            else:
                shape = chord_voicing(item["name"], hand) if item["name"] else None
                positions = shape or place_notes(item["play"], fretboard, hand, previous)

            if positions:
                previous = positions[0]
            open_string = item["kind"] == "note" and positions and positions[0][1] == 0
            results.append({"time": item["start"], "kind": item["kind"], "label": label_of(item),
                            "hand": hand, "positions": positions,
                            "guess": hand is None and not open_string})   # an open string needs no hand

        if debug_name:
            save_debug(frame, box, current, tips,
                       f"outputs/debug_{debug_name}_note_{len(results)}.png")

    frame_no = 0
    while True:
        # 2. is anything played at this frame?
        if frame_no in items_at_frame:
            place(frame, items_at_frame[frame_no])

        # 3. move on to the next frame and update the tracking
        ok, next_frame = cap.read()
        if not ok:
            break
        frame = upright(next_frame, rotation)
        frame_no += 1
        seconds = frame_no / fps
        if not tracking:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        new, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, gray, features, None,
                                                  winSize=(21, 21), maxLevel=3)
        keep = status.ravel() == 1
        features, original = new[keep], original[keep]
        if len(features) < MIN_POINTS:
            # don't stop: keep the last known position so the rest of the song still gets placed
            tracking = False
            warn("lost", f"Lost track of the guitar at {seconds:.1f} s (part of the guitar probably "
                         f"left the frame or was covered). Notes after that may be on the wrong fret.")
            continue

        motion, _ = cv2.estimateAffinePartial2D(original, features, method=cv2.RANSAC,
                                                ransacReprojThreshold=3.0)
        if motion is not None:
            scale = np.hypot(motion[0, 0], motion[1, 0])   # how much bigger/smaller vs the first frame
            if 0.75 < scale < 1.3:
                current = cv2.transform(clicks, motion)
        prev_gray = gray

        # are the nut and 12th fret still in the picture?
        tracked_nut, tracked_12 = current.reshape(-1, 2)
        if not (0 <= tracked_nut[0] < width and 0 <= tracked_nut[1] < height):
            warn("nut", f"The nut end of the neck left the frame at {seconds:.1f} s. "
                        f"Notes after that may be less accurate.")
        if not (0 <= tracked_12[0] < width and 0 <= tracked_12[1] < height):
            warn("fret12", f"The middle of the neck (12th fret) left the frame at {seconds:.1f} s. "
                           f"Notes after that may be less accurate.")

    # notes heard after the last video frame: use the last frame instead of dropping them
    for late in sorted(k for k in items_at_frame if k > frame_no):
        place(frame, items_at_frame[late])

    cap.release()

    guesses = sum(1 for r in results if r["guess"])
    if guesses:
        warn("no-hand", f"The fretting hand wasn't found for {guesses} of {len(results)} notes or chords, "
                        f"so their frets are a best guess (marked ? in the list). If most are marked, "
                        f"check the right/left-handed setting.")
    return results


def tab_columns(results):
    """What render_tab needs: a (string, fret) for a note, a list of them for a chord."""
    return [r["positions"][0] if r["kind"] == "note" else r["positions"]
            for r in results if r["positions"]]


def main():
    nut, fret_12 = click_two_points(first_frame(VIDEO_PATH))
    results = video_to_tab(VIDEO_PATH, AUDIO_PATH, nut, fret_12, debug_name=NAME)

    for r in results:
        where = f"hand ~{r['hand']:.2f}" if r["hand"] is not None else "no hand"
        spots = ", ".join(describe_position(p) for p in r["positions"])
        print(f"{r['time']:5.2f}s  {r['label']} ({where}): {spots}")
    print()
    print("\n".join(render_tab(tab_columns(results))))


if __name__ == "__main__":
    main()