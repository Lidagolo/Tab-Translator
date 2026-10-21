from fretvision.tab import render_tab


def test_single_note():
    assert render_tab([(1, 9)]) == [
        "e|---|",
        "B|---|",
        "G|---|",
        "D|---|",
        "A|-9-|",
        "E|---|",
    ]


def test_two_digit_fret_widens_column():
    assert render_tab([(0, 14)]) == [
        "e|----|",
        "B|----|",
        "G|----|",
        "D|----|",
        "A|----|",
        "E|-14-|",
    ]


def test_open_string():
    assert render_tab([(5, 0)]) == [
        "e|-0-|",
        "B|---|",
        "G|---|",
        "D|---|",
        "A|---|",
        "E|---|",
    ]
    
def test_melody_one_column_per_note():
    assert render_tab([(1, 9), (2, 4), (3, 2)]) == [
        "e|---------|",
        "B|---------|",
        "G|-------2-|",
        "D|----4----|",
        "A|-9-------|",
        "E|---------|",
    ]


def test_each_column_has_its_own_width():
    assert render_tab([(0, 14), (1, 9)]) == [
        "e|-------|",
        "B|-------|",
        "G|-------|",
        "D|-------|",
        "A|-----9-|",
        "E|-14----|",
    ]


def test_no_notes_gives_empty_bars():
    assert render_tab([]) == ["e||", "B||", "G||", "D||", "A||", "E||"]