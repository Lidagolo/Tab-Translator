"""
A Note represents a single pitch. Notes are stored internally as a MIDI number.

How Midi numbering works:
0 = C-1 (very low, lowest possible C)
60 = C4 (middle c)
127 = G9 (highest possible G)

On guitar / bass:
Guitar low E (open 6th string) = MIDI 40 = E2
Bass low E (open 4th string *change if more strings*) = MIDI 28 = E1

Scale:
C, C#/Db, D, D#/Eb, E, F, F#/Gb, G, G#/Ab, A, A#/Bb, B, C (oct up)
"""

from __future__ import annotations

# Pitch class nums: 0 = C, 1 = C#, 2 = D, ..., 11 = B
# Two parallel lists bc pitch can be written sharp or flat
# For example C# = Db, they are same MIDI number
_SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

# Build a reverse lookup: name -> pitch class number
# This takes in (ex:) "F#" and "Gb" as valid imputs -> both map to 6
_NAME_TO_PC: dict[str, int] = {}
for _pc, _name in enumerate(_SHARP_NAMES):
    _NAME_TO_PC[_name] = _pc
for _pc, _name in enumerate(_FLAT_NAMES):
    _NAME_TO_PC[_name] = _pc


class Note:
    """
    An immutable pitch identified by MIdI number
    """

    def __init__(self, midi: int):
       # check if it is an int
       if not isinstance(midi, int):
           raise TypeError("midi must be an int")
       if not 0 <= midi <= 127:
           raise ValueError(f"midi must be between 0 and 127, got {midi}")
       self._midi = midi


    # --- Properties ---
    """
    These use @property so callers write 'note.midi' w/o parenthesis
    Read-only accessors
    """
    
    @property
    def midi(self) -> int:
        """ The midi number 0-127 """
        return self._midi
    
    @property
    def pitch_class(self) -> int:
        """Pitch class 0-11, where 0 is C and so on. Ignoring octave"""
        return self._midi % 12
    
    @property
    def octave(self) -> int:
        """Middle C (midi 60) is octave 4. Midi 0 is c-1, 12 is c0"""
        return self._midi // 12 - 1
    

    # --- constructors ---
    """
    Alternative way to build note other than note(midi_num)
    Take a note name and convert it into a midi
    """

    @classmethod
    def from_name(cls, name: str) -> Note:
        """
        This lets us parse a note like E2 or F#4 or even C-1 !
        Middle C is C4 like specified at the top
        This accounts for an allows things like  F#4 and Gb4 to produce same Note
        """
        if not name:
            raise ValueError("note name is empty")
        
        # Split into pitch class part and octive by scanning name
        # start from the back to get octive first, should be int + maybe a -
        i = len(name) - 1
        while i > 0 and (name[i].isdigit() or name[i] == "-"):
            i -= 1
        pc_part = name[: i + 1] # the begining before minus or number
        oct_part = name[i + 1 :] # the end part that contains number or minus

        if pc_part not in _NAME_TO_PC:
            raise ValueError(f"unknown pitch class: {pc_part} in {name}")
        try:
            octave = int(oct_part)
        except ValueError:
            raise ValueError(f"not an octave: {oct_part} in {name}")
        
        # now that we have a pitch class and octave lets do some math to find the midi
        pc = _NAME_TO_PC[pc_part]
        midi = (octave + 1) * 12 + pc
        return cls(midi)


    # --- Rendering ---
    """
    Render this note as a string like 'E2' or F#4'

    Sharp spellings are used by default if use flat = true then flat
    """
    
    def name(self, use_flats: bool = False) -> str:
        names = _FLAT_NAMES if use_flats else _SHARP_NAMES
        return f"{names[self.pitch_class]}{self.octave}"
    
    # --- operations ---
    """
    Return a new Note shifted by semitones
    positive shifts up and negative shifts down 
    rasises ValurError if the return would be outside the midi range
    """
    def transpose(self, semitones: int) -> Note:
        return Note(self._midi + semitones)
    
    # --- magic methods ---
    def __eq__(self, other: object) -> bool:
        """
        Called when python evals a == b
        Two Notes are equal if and only if they have the SAME MIDI
        """
        if not isinstance(other, Note):
            return NotImplemented
        return self._midi == other._midi
    
    def __hash__(self) -> int:
        """
        Called when pythin needs to hash the Note (for sets, dict keys)
        we hash by midi. rule: if a == b then hash(a) == hash(b)
        comparison
        """
        return hash(self._midi)
    
    def __repr__(self) -> str:
        """
        called when pythond needs str representation
        shown in REPL in error message and debuggers
        """
        return f"Note({self._midi})"
    
    def __add__(self, other: object) -> Note:
        """Note + Interval → Note (transpose up by the interval)."""
        from fretvision.theory.interval import Interval
        if isinstance(other, Interval):
            return Note(self._midi + other.semitones)
        return NotImplemented

    def __sub__(self, other: object):
        """Note - Interval → Note (transpose down).
        Note - Note → Interval (signed distance from other to self).
        """
        from fretvision.theory.interval import Interval
        if isinstance(other, Interval):
            return Note(self._midi - other.semitones)
        if isinstance(other, Note):
            return Interval(self._midi - other._midi)
        return NotImplemented
    
    def __radd__(self, other: object) -> Note:
        """Interval + Note → Note."""
        from fretvision.theory.interval import Interval
        if isinstance(other, Interval):
            return Note(self._midi + other.semitones)
        return NotImplemented
    
    