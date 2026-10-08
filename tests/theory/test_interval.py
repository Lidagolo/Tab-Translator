"""Tests for the Interval class."""

import pytest
from fretvision.theory.interval import Interval
from fretvision.theory.note import Note


# ----------------------------------------------------------------
# Construction
# ----------------------------------------------------------------

class TestConstruction:
    """Interval(semitones) - direct construction."""

    def test_positive(self):
        assert Interval(7).semitones == 7

    def test_negative(self):
        assert Interval(-7).semitones == -7

    def test_zero(self):
        assert Interval(0).semitones == 0

    def test_large_positive(self):
        # No range restriction on intervals.
        assert Interval(100).semitones == 100

    def test_large_negative(self):
        assert Interval(-100).semitones == -100

    def test_float_rejected(self):
        with pytest.raises(TypeError):
            Interval(7.0)

    def test_string_rejected(self):
        with pytest.raises(TypeError):
            Interval("7")


# ----------------------------------------------------------------
# from_name parser
# ----------------------------------------------------------------

class TestFromName:
    """Interval.from_name('P5') - parse an interval-name string."""

    def test_short_form(self):
        assert Interval.from_name("P5").semitones == 7

    def test_full_form(self):
        assert Interval.from_name("Perfect Fifth").semitones == 7

    def test_major_third_short(self):
        assert Interval.from_name("M3").semitones == 4

    def test_minor_third_short(self):
        assert Interval.from_name("m3").semitones == 3

    def test_major_and_minor_are_distinct(self):
        # Case matters: M3 != m3
        assert Interval.from_name("M3").semitones != Interval.from_name("m3").semitones

    def test_tritone(self):
        assert Interval.from_name("TT").semitones == 6

    def test_unison(self):
        assert Interval.from_name("P1").semitones == 0

    def test_octave(self):
        assert Interval.from_name("P8").semitones == 12

    def test_descending_short(self):
        assert Interval.from_name("-P5").semitones == -7

    def test_descending_full(self):
        assert Interval.from_name("-Major Third").semitones == -4

    def test_empty_rejected(self):
        with pytest.raises(ValueError):
            Interval.from_name("")

    def test_unknown_rejected(self):
        with pytest.raises(ValueError):
            Interval.from_name("junk")

    def test_case_sensitive_perfect(self):
        # Lowercase p not accepted.
        with pytest.raises(ValueError):
            Interval.from_name("p5")


# ----------------------------------------------------------------
# name() renderer
# ----------------------------------------------------------------

class TestName:
    """interval.name() - render an Interval as a string."""

    def test_full_form_default(self):
        assert Interval(7).name() == "Perfect Fifth"

    def test_short_form(self):
        assert Interval(7).name(short=True) == "P5"

    def test_minor_third_short(self):
        assert Interval(3).name(short=True) == "m3"

    def test_major_third_short(self):
        assert Interval(4).name(short=True) == "M3"

    def test_tritone(self):
        assert Interval(6).name() == "Tritone"

    def test_octave(self):
        assert Interval(12).name() == "Perfect Octave"

    def test_descending_full(self):
        assert Interval(-7).name() == "-Perfect Fifth"

    def test_descending_short(self):
        assert Interval(-4).name(short=True) == "-M3"

    def test_compound_falls_back_to_raw(self):
        # Intervals larger than an octave aren't in the name table.
        assert Interval(15).name() == "15 semitones"

    def test_compound_descending(self):
        assert Interval(-15).name() == "-15 semitones"


# ----------------------------------------------------------------
# Roundtrip: from_name and name are inverses
# ----------------------------------------------------------------

class TestRoundtrip:
    """Every named interval roundtrips through name() and from_name()."""

    def test_full_names_roundtrip(self):
        for s in range(-12, 13):
            i = Interval(s)
            assert Interval.from_name(i.name()).semitones == s, f"failed at {s}"

    def test_short_names_roundtrip(self):
        for s in range(-12, 13):
            i = Interval(s)
            assert Interval.from_name(i.name(short=True)).semitones == s, f"failed at {s}"


# ----------------------------------------------------------------
# Named constants
# ----------------------------------------------------------------

class TestConstants:
    """The Interval.PERFECT_FIFTH etc. constants."""

    def test_perfect_unison(self):
        assert Interval.PERFECT_UNISON.semitones == 0

    def test_minor_third(self):
        assert Interval.MINOR_THIRD.semitones == 3

    def test_major_third(self):
        assert Interval.MAJOR_THIRD.semitones == 4

    def test_perfect_fifth(self):
        assert Interval.PERFECT_FIFTH.semitones == 7

    def test_perfect_octave(self):
        assert Interval.PERFECT_OCTAVE.semitones == 12

    def test_constants_equal_direct_construction(self):
        assert Interval.PERFECT_FIFTH == Interval(7)

    def test_all_thirteen_defined(self):
        # Every semitone from 0 to 12 should have a matching constant.
        expected = [
            Interval.PERFECT_UNISON,
            Interval.MINOR_SECOND,
            Interval.MAJOR_SECOND,
            Interval.MINOR_THIRD,
            Interval.MAJOR_THIRD,
            Interval.PERFECT_FOURTH,
            Interval.TRITONE,
            Interval.PERFECT_FIFTH,
            Interval.MINOR_SIXTH,
            Interval.MAJOR_SIXTH,
            Interval.MINOR_SEVENTH,
            Interval.MAJOR_SEVENTH,
            Interval.PERFECT_OCTAVE,
        ]
        for i, interval in enumerate(expected):
            assert interval.semitones == i


# ----------------------------------------------------------------
# Arithmetic on intervals
# ----------------------------------------------------------------

class TestIntervalArithmetic:
    """__add__, __sub__, __neg__ on Interval."""

    def test_add_intervals(self):
        assert (Interval(4) + Interval(3)).semitones == 7

    def test_major_plus_minor_third_is_fifth(self):
        assert Interval.MAJOR_THIRD + Interval.MINOR_THIRD == Interval.PERFECT_FIFTH

    def test_sub_intervals(self):
        assert (Interval(7) - Interval(3)).semitones == 4

    def test_neg(self):
        assert (-Interval(7)).semitones == -7

    def test_neg_of_negative(self):
        assert (-Interval(-7)).semitones == 7

    def test_add_to_non_interval_raises(self):
        with pytest.raises(TypeError):
            Interval(7) + "P5"


# ----------------------------------------------------------------
# Interop with Note
# ----------------------------------------------------------------

class TestInteropWithNote:
    """Note + Interval, Note - Interval, Note - Note, Interval + Note."""

    def test_note_plus_interval_goes_up(self):
        c4 = Note.from_name("C4")
        g4 = c4 + Interval(7)
        assert g4.name() == "G4"

    def test_interval_plus_note_same_result(self):
        c4 = Note.from_name("C4")
        assert Interval(7) + c4 == c4 + Interval(7)

    def test_note_minus_interval_goes_down(self):
        c4 = Note.from_name("C4")
        assert (c4 - Interval(5)).name() == "G3"

    def test_note_minus_note_gives_interval(self):
        c4 = Note.from_name("C4")
        g4 = Note.from_name("G4")
        assert (g4 - c4).semitones == 7

    def test_descending_distance_negative(self):
        c4 = Note.from_name("C4")
        g4 = Note.from_name("G4")
        assert (c4 - g4).semitones == -7

    def test_distance_is_perfect_fifth(self):
        c4 = Note.from_name("C4")
        g4 = Note.from_name("G4")
        assert (g4 - c4) == Interval.PERFECT_FIFTH

    def test_note_plus_note_raises(self):
        c4 = Note.from_name("C4")
        with pytest.raises(TypeError):
            c4 + c4

    def test_transposed_out_of_range_raises(self):
        high = Note.from_name("G9")  # MIDI 127
        with pytest.raises(ValueError):
            high + Interval(5)


# ----------------------------------------------------------------
# Equality, hashing, repr
# ----------------------------------------------------------------

class TestEquality:
    """__eq__ for Interval."""

    def test_equal_intervals(self):
        assert Interval(7) == Interval(7)

    def test_unequal_intervals(self):
        assert Interval(7) != Interval(4)

    def test_signs_matter(self):
        assert Interval(7) != Interval(-7)

    def test_not_equal_to_int(self):
        assert Interval(7) != 7

    def test_constant_equals_construction(self):
        assert Interval.PERFECT_FIFTH == Interval(7)


class TestHashing:
    """__hash__ for Interval - usable in sets and dicts."""

    def test_equal_intervals_hash_same(self):
        assert hash(Interval(7)) == hash(Interval(7))

    def test_set_dedupes(self):
        s = {Interval(7), Interval(7), Interval(4)}
        assert len(s) == 2

    def test_usable_as_dict_key(self):
        d = {Interval(4): "third", Interval(7): "fifth"}
        assert d[Interval(4)] == "third"
        assert d[Interval(7)] == "fifth"


class TestRepr:
    """__repr__ for Interval."""

    def test_shows_semitones(self):
        assert repr(Interval(7)) == "Interval(7)"

    def test_shows_negative(self):
        assert repr(Interval(-7)) == "Interval(-7)"

    def test_shows_zero(self):
        assert repr(Interval(0)) == "Interval(0)"