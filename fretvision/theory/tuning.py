"""
Tuning describes how strings on guitar/bass are tuned

Standard guitar: [E2, A2, D3, G3, B3, E4]
Standard bass: [E1, A1, D2, G2]
5-string bass: [B0, E1, A1, D2, G2]

*not standard tuing may be added later
"""

from __future__ import annotations
from fretvision.theory.note import Note

class Tuning:
    """
    An ordered list of the open-string notes, low to high
    THIS IS Immutable
    """

    def __init__(self, notes: list[Note], name: str | None = None):
        if not notes:
            raise ValueError("tuning must have at least 1 string")
        if not all(isinstance(n, Note) for n in notes):
            raise TypeError("all notes must be a Note")
        self._notes = tuple(notes)
        self._name = name

    # --- Properties ---

    @property
    def notes(self) -> tuple:
        """the tuple of open-string notes, low to high"""
        return self._notes
    
    @property
    def num_string(self) -> int: 
        """ number of strings"""
        return len(self._notes)
    
    @property
    def name(self) -> str | None:
        return self._name
    
STANDARD_GUITAR = Tuning([
    Note.from_name("E2"),
    Note.from_name("A2"),
    Note.from_name("D3"),
    Note.from_name("G3"),
    Note.from_name("B3"),
    Note.from_name("E4")
])

STANDARD_BASS = Tuning([
    Note.from_name("E1"),
    Note.from_name("A1"),
    Note.from_name("D2"),
    Note.from_name("G2"),
])
