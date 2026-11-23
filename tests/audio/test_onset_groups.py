from scripts.audio_step_08_onset_groups import sounding, multi_stretches

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


class FakeNote:
    """Pretends to be basic-pitch's note, so tests don't need audio."""
    def __init__(self, midi):
        self.midi = midi

    def name(self):
        return NAMES[self.midi % 12] + str(self.midi // 12 - 1)


def ev(midi, start, end, velocity=0.8):
    return {"note": FakeNote(midi), "start": start, "end": end,
            "duration": end - start, "velocity": velocity}


def test_single_note_is_not_several_notes():
    events = [ev(40, 0.0, 2.0)]                      # E2 alone
    assert multi_stretches(events) == []


def test_two_notes_together_make_one_stretch():
    events = [ev(40, 0.0, 1.0), ev(47, 0.0, 1.0)]    # E2 + B2 (power chord)
    stretches = multi_stretches(events)
    assert len(stretches) == 1
    assert stretches[0][2] == ["B", "E"]


def test_fast_melody_overlap_is_not_a_chord():
    events = [ev(57, 0.0, 1.0), ev(59, 0.8, 2.0)]    # A3 then B3, overlap 0.2 s
    assert multi_stretches(events) == []


def test_quieter_harmonic_is_ignored():
    events = [ev(40, 0.0, 1.0, 0.9), ev(59, 0.0, 1.0, 0.5)]   # B3 = E2 + 19
    assert sounding(events, 0.5) == ["E"]
    assert multi_stretches(events) == []


def test_faint_note_is_ignored():
    events = [ev(40, 0.0, 1.0, 0.9), ev(43, 0.0, 1.0, 0.2)]   # faint G
    assert sounding(events, 0.5) == ["E"]


def test_short_dip_does_not_split_stretch():
    events = [ev(40, 0.0, 3.0), ev(47, 0.0, 1.0), ev(47, 1.2, 2.5)]   # B drops out 0.2 s
    assert len(multi_stretches(events)) == 1


def test_long_gap_splits_stretch():
    events = [ev(40, 0.0, 3.0), ev(47, 0.0, 1.0), ev(47, 1.5, 2.5)]   # B gone 0.5 s
    assert len(multi_stretches(events)) == 2

    