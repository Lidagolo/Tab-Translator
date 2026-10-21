"""Render (string, fret) positions as guitar tablature."""

# Indexed by internal string number: 0 = low E ... 5 = high e
LABELS = ["E", "A", "D", "G", "B", "e"]


def render_tab(positions):
    """Return the tab as a list of lines, high e on top."""
    lines = []
    for s in range(5, -1, -1):           # one line per string, high e first
        line = LABELS[s] + "|"
        for string, fret in positions:   # one column per note
            width = len(str(fret))
            if s == string:
                line += "-" + str(fret) + "-"
            else:
                line += "-" * (width + 2)
        lines.append(line + "|")
    return lines
