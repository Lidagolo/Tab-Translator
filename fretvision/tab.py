"""Renders (string, fret) positions into guitar tablature!"""

# Indexed by internal string number: 0 = low E ... 5 = high e
LABELS = ["E", "A", "D", "G", "B", "e"]

# Guitarist numbering, indexed by internal string number (0 = low E = "6th")
ORDINALS = ["6th", "5th", "4th", "3rd", "2nd", "1st"]


def describe_position(position):
    """E.g. (1, 9) -> '5th string (A), fret 9'"""
    string, fret = position
    where = "open" if fret == 0 else f"fret {fret}"
    return f"{ORDINALS[string]} string ({LABELS[string]}), {where}"

def render_tab(positions):
    """Return the tab as a list of lines, high e on top.
    Each item is one column: a (string, fret) note, or a list of notes (chord or such) played together."""
    columns = [item if isinstance(item, list) else [item] for item in positions]
    lines = []
    for s in range(5, -1, -1):              # one line per string, high e first
        line = LABELS[s] + "|"
        for column in columns:
            width = max(len(str(fret)) for _, fret in column)   # widest fret in this column
            frets = dict(column)                                # string -> fret
            if s in frets:
                text = str(frets[s])
                line += "-" + text + "-" * (width - len(text) + 1)
            else:
                line += "-" * (width + 2)
        lines.append(line + "|")
    return lines
