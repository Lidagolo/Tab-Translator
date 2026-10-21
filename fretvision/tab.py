"""Render (string, fret) positions as guitar tablature."""

# Indexed by internal string number: 0 = low E ... 5 = high e
LABELS = ["E", "A", "D", "G", "B", "e"]


def render_tab(positions):
    """Return the tab as a list of lines, high e on top."""
    string, fret = positions[0]          # just one note for now
    width = len(str(fret))               # "9" -> 1, "14" -> 2

    lines = []
    for s in range(5, -1, -1):           # 5, 4, 3, 2, 1, 0: high e first
        if s == string:
            cell = "-" + str(fret) + "-"
        else:
            cell = "-" * (width + 2)     # same length as the note's cell
        lines.append(LABELS[s] + "|" + cell + "|")
    return lines
