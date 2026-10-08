"""
An Interval represents a distance between two pitches, measured in semitones.

All intervals are directed ex:
interval(7) = up a perfect 5th
interval(-7)= down a perfect 5th
interval(0) = no change

nameing convention:
P = Perfect (unision, 4th, 5th, octave)
M = Major (2nd, 3rd, 6th, 7th)
m = minor (2nd, 3rd, 6th, 7th) *case matters*
TT = Tritone (6 semitones)
"""

from __future__ import annotations

_INTERVAL_NAMES: dict[int, tuple[str, str]] = {
    0: ("Perfect Unison", "P1"),
    1: ("Minor Second", "m2"),
    2: ("Major Second", "M2"),
    3: ("Minor Third", "m3"),
    4: ("Major Third", "M3"),
    5: ("Perfect Forth", "P4"),
    6: ("Tritone", "TT"),
    7: ("Perfect Fifth", "P5"),
    8: ("Minor Sixth", "m6"),
    9: ("Major Sixth", "M6"),
    10: ("Minor Seventh", "m7"),
    11: ("Major Seventh", "M7"),
    12: ("Perfect Octave", "P8"),
}

# Reverese lookup: any name to semitones
_NAME_TO_SEMITONES: dict[str, int] = {}
for _semi, (_full, _short) in _INTERVAL_NAMES.items():
    _NAME_TO_SEMITONES[_full] = _semi
    _NAME_TO_SEMITONES[_short] = _semi

class Interval:
    """ An imutabel directed distace between pitches (measured in semitones)"""
    
    def __init__(self, semitones: int):
        if not isinstance(semitones, int):
            raise TypeError(f"semitone must be an int and I got {type(semitones).__name__}")
        self._semitones = semitones

    # --- Properties ---

    @property
    def semitones(self) -> int:
        """ positive = up and negative = down"""
        return self._semitones
    
    # --- contsurctors ---

    @classmethod
    def from_name(cls, name: str) -> Interval:
        """ get the interval from name"""
        if not name:
            raise ValueError("interval name can't be empty")
        
        if name.startswith("-"):
            sign = -1
            body = name[1:]
        else:
            sign = 1
            body = name
        
        if body not in _NAME_TO_SEMITONES:
            raise ValueError(f"unknown interval: {name}")
        
        return cls(sign * _NAME_TO_SEMITONES[body])
    
    # --- rendering ---

    def name(self, short: bool = False) -> str:
        """if true use the short form if false use the full form"""
        magnitude = abs(self._semitones)

        if magnitude not in _INTERVAL_NAMES:
            sign = "-" if self.semitones < 0 else ""
            return f"{sign}{magnitude} semitones"
        
        full, short_name = _INTERVAL_NAMES[magnitude]
        base = short_name if short else full
        start = "-" if self.semitones < 0 else ""
        return f"{start}{base}"
    
    # ---- Arithmetic ----

    def __add__(self, other: object) -> Interval:
        """Interval + Interval = Interval (compose two intervals)."""
        if isinstance(other, Interval):
            return Interval(self._semitones + other._semitones)
        return NotImplemented

    def __sub__(self, other: object) -> Interval:
        """Interval - Interval = Interval (difference of two intervals)."""
        if isinstance(other, Interval):
            return Interval(self._semitones - other._semitones)
        return NotImplemented

    def __neg__(self) -> Interval:
        """-Interval → Interval (flip direction)."""
        return Interval(-self._semitones)

    # ---- magic methods ----

    def __eq__(self, other: object) -> bool:
        """Two Intervals are equal iff they have the same semitone count."""
        if not isinstance(other, Interval):
            return NotImplemented
        return self._semitones == other._semitones

    def __hash__(self) -> int:
        """Hash by semitone count so Intervals can go in sets and dict keys."""
        return hash(self._semitones)

    def __repr__(self) -> str:
        """Developer-facing representation."""
        return f"Interval({self._semitones})"
    
# --- named constants (for easines) ---
Interval.PERFECT_UNISON = Interval(0)
Interval.MINOR_SECOND = Interval(1)
Interval.MAJOR_SECOND = Interval(2)
Interval.MINOR_THIRD = Interval(3)
Interval.MAJOR_THIRD = Interval(4)
Interval.PERFECT_FOURTH = Interval(5)
Interval.TRITONE = Interval(6)
Interval.PERFECT_FIFTH = Interval(7)
Interval.MINOR_SIXTH = Interval(8)
Interval.MAJOR_SIXTH = Interval(9)
Interval.MINOR_SEVENTH = Interval(10)
Interval.MAJOR_SEVENTH = Interval(11)
Interval.PERFECT_OCTAVE = Interval(12)
