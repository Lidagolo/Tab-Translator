"""
A fretboard combines a tuning with a number of frets 
to show "what note is at (string, fret)"
"""

from __future__ import annotations
from fretvision.theory.note import Note
from fretvision.theory.interval import Interval
from fretvision.theory.tuning import Tuning

# String numbering (internal): 0 = low E (thickest) ... 5 = high e (thinnest).
# This matches the tuning list order. Guitarist numbering is the reverse
# (1 = high e, 6 = low E) and should only be used for display.

class Fretboard:
    def __init__(self, tuning: Tuning, num_frets: int = 24):
        self._tuning = tuning
        self._num_frets = num_frets

    # --- properties ---

    @property
    def tuning(self) -> Tuning:
        return self._tuning
    
    @property
    def num_frets(self) -> int:
        return self._num_frets
    
    def note_at(self, string: int, fret: int) -> Note:
        """Note at (string, fret). string 0 is the lowest btw"""
        open_string = self._tuning.notes[string]
        return open_string + Interval(fret)
    
    def positions_for(self, note: Note) -> list[tuple[int, int]]:
        """Return all (string, fret) positions where `note` can be played.
        
        String indices are 0-based, low to high (string 0 = lowest-pitched).
        Fret 0 is the open string.
        Only positions within the fretboard's fret range are returned.
        """
        positions = []
        for string_idx, open_note in enumerate(self._tuning.notes):
            fret = note.midi - open_note.midi
            if 0 <= fret <= self._num_frets:
                positions.append((string_idx, fret))
        return positions
    