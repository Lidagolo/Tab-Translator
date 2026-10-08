"""Tests for the Note class."""

import pytest
from fretvision.theory.note import Note


# ----------------------------------------------------------------
# Construction
# ----------------------------------------------------------------

class TestConstruction:
    """Note(midi) - direct construction with a MIDI number."""

    def test_valid_midi_stored(self):
        assert Note(60).midi == 60

    def test_lowest_midi_accepted(self):
        assert Note(0).midi == 0

    def test_highest_midi_accepted(self):
        assert Note(127).midi == 127

    def test_negative_midi_rejected(self):
        with pytest.raises(ValueError):
            Note(-1)

    def test_too_high_midi_rejected(self):
        with pytest.raises(ValueError):
            Note(128)

    def test_float_rejected(self):
        with pytest.raises(TypeError):
            Note(60.0)

    def test_string_rejected(self):
        with pytest.raises(TypeError):
            Note("60")

    def test_bool_edge_case(self):
        # In Python, bool is a subclass of int, so Note(True) technically works.
        # Just documenting the behavior; not asserting either way here.
        # This is here to make you think about whether you care.
        n = Note(True)
        assert n.midi == 1


# ----------------------------------------------------------------
# from_name parser
# ----------------------------------------------------------------

class TestFromName:
    """Note.from_name('C4') - parse a note-name string into a Note."""

    def test_middle_c(self):
        assert Note.from_name("C4").midi == 60

    def test_guitar_low_e(self):
        assert Note.from_name("E2").midi == 40

    def test_bass_low_e(self):
        assert Note.from_name("E1").midi == 28

    def test_sharp(self):
        assert Note.from_name("F#4").midi == 66

    def test_flat_maps_same_as_sharp(self):
        assert Note.from_name("Gb4").midi == Note.from_name("F#4").midi

    def test_all_five_sharp_flat_pairs(self):
        pairs = [("C#", "Db"), ("D#", "Eb"), ("F#", "Gb"), ("G#", "Ab"), ("A#", "Bb")]
        for sharp, flat in pairs:
            assert Note.from_name(f"{sharp}4").midi == Note.from_name(f"{flat}4").midi

    def test_lowest_note(self):
        assert Note.from_name("C-1").midi == 0

    def test_highest_note(self):
        assert Note.from_name("G9").midi == 127

    def test_empty_string_rejected(self):
        with pytest.raises(ValueError):
            Note.from_name("")

    def test_unknown_pitch_class_rejected(self):
        with pytest.raises(ValueError):
            Note.from_name("H4")

    def test_missing_octave_rejected(self):
        with pytest.raises(ValueError):
            Note.from_name("C")

    def test_out_of_range_rejected(self):
        # C-2 would be MIDI -12, which is invalid.
        with pytest.raises(ValueError):
            Note.from_name("C-2")

    def test_too_high_rejected(self):
        # G10 would be MIDI 139, invalid.
        with pytest.raises(ValueError):
            Note.from_name("G10")

    def test_case_sensitive(self):
        # Lowercase not accepted (design decision).
        with pytest.raises(ValueError):
            Note.from_name("c4")


# ----------------------------------------------------------------
# Properties
# ----------------------------------------------------------------

class TestProperties:
    """midi, pitch_class, octave - read-only accessors."""

    def test_midi_property(self):
        assert Note(60).midi == 60

    def test_pitch_class_c(self):
        assert Note(60).pitch_class == 0

    def test_pitch_class_b(self):
        assert Note(71).pitch_class == 11

    def test_pitch_class_wraps_across_octaves(self):
        # Every C has pitch class 0, regardless of octave.
        assert Note(0).pitch_class == 0
        assert Note(12).pitch_class == 0
        assert Note(60).pitch_class == 0
        assert Note(120).pitch_class == 0

    def test_octave_middle_c(self):
        assert Note(60).octave == 4

    def test_octave_guitar_low_e(self):
        assert Note(40).octave == 2

    def test_octave_lowest_midi(self):
        assert Note(0).octave == -1

    def test_midi_is_read_only(self):
        n = Note(60)
        with pytest.raises(AttributeError):
            n.midi = 99


# ----------------------------------------------------------------
# name() renderer
# ----------------------------------------------------------------

class TestName:
    """note.name() - render a Note as a string."""

    def test_middle_c(self):
        assert Note(60).name() == "C4"

    def test_guitar_low_e(self):
        assert Note(40).name() == "E2"

    def test_sharp_by_default(self):
        assert Note(66).name() == "F#4"

    def test_flat_with_flag(self):
        assert Note(66).name(use_flats=True) == "Gb4"

    def test_lowest_note(self):
        assert Note(0).name() == "C-1"

    def test_highest_note(self):
        assert Note(127).name() == "G9"

    def test_natural_notes_unchanged_by_flag(self):
        # C, D, E, F, G, A, B have no accidental, so use_flats shouldn't matter.
        for midi in [60, 62, 64, 65, 67, 69, 71]:  # C4 through B4
            assert Note(midi).name() == Note(midi).name(use_flats=True)


# ----------------------------------------------------------------
# Roundtrip: from_name and name are inverses
# ----------------------------------------------------------------

class TestRoundtrip:
    """Property-based check: name() and from_name() undo each other."""

    def test_all_midi_values_roundtrip(self):
        for midi in range(128):
            n = Note(midi)
            reparsed = Note.from_name(n.name())
            assert reparsed.midi == midi, f"failed at MIDI {midi}"

    def test_flat_spellings_also_roundtrip(self):
        for midi in range(128):
            n = Note(midi)
            reparsed = Note.from_name(n.name(use_flats=True))
            assert reparsed.midi == midi, f"failed at MIDI {midi} (flat)"


# ----------------------------------------------------------------
# transpose
# ----------------------------------------------------------------

class TestTranspose:
    """note.transpose(n) - shift by semitones."""

    def test_up_a_fifth(self):
        assert Note(60).transpose(7).midi == 67

    def test_down_an_octave(self):
        assert Note(60).transpose(-12).midi == 48

    def test_zero_is_identity(self):
        assert Note(60).transpose(0).midi == 60

    def test_returns_new_note_not_mutation(self):
        n = Note(60)
        n.transpose(7)  # discard the result
        assert n.midi == 60  # original unchanged

    def test_can_chain(self):
        assert Note(60).transpose(7).transpose(5).midi == 72

    def test_too_high_rejected(self):
        with pytest.raises(ValueError):
            Note(120).transpose(20)

    def test_too_low_rejected(self):
        with pytest.raises(ValueError):
            Note(5).transpose(-10)


# ----------------------------------------------------------------
# Equality, hashing, repr
# ----------------------------------------------------------------

class TestEquality:
    """__eq__ - equality by MIDI number."""

    def test_equal_notes(self):
        assert Note(60) == Note(60)

    def test_unequal_notes(self):
        assert Note(60) != Note(61)

    def test_not_equal_to_int(self):
        assert Note(60) != 60

    def test_not_equal_to_string(self):
        assert Note(60) != "C4"

    def test_not_equal_to_none(self):
        assert Note(60) is not None
        assert Note(60) != None


class TestHashing:
    """__hash__ - Notes usable in sets and as dict keys."""

    def test_equal_notes_hash_same(self):
        assert hash(Note(60)) == hash(Note(60))

    def test_set_dedupes(self):
        s = {Note(60), Note(60), Note(61)}
        assert len(s) == 2

    def test_usable_as_dict_key(self):
        d = {Note(60): "middle C", Note(40): "guitar low E"}
        assert d[Note(60)] == "middle C"
        assert d[Note(40)] == "guitar low E"


class TestRepr:
    """__repr__ - developer-facing string form."""

    def test_shows_midi(self):
        assert repr(Note(60)) == "Note(60)"

    def test_shows_edge_values(self):
        assert repr(Note(0)) == "Note(0)"
        assert repr(Note(127)) == "Note(127)"