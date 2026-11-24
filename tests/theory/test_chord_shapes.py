from fretvision.theory.chord_shapes import chord_voicing


def test_open_e_major():
    assert chord_voicing("E") == [(0, 0), (1, 2), (2, 2), (3, 1), (4, 0), (5, 0)]


def test_open_a_minor_skips_low_e():
    assert chord_voicing("Am") == [(1, 0), (2, 2), (3, 2), (4, 1), (5, 0)]


def test_power_chord_uses_three_strings():
    assert chord_voicing("E5") == [(0, 0), (1, 2), (2, 2)]


def test_hand_low_picks_open_shape():
    assert chord_voicing("G", hand=2.5) == [(0, 3), (1, 2), (2, 0), (3, 0), (4, 0), (5, 3)]


def test_hand_higher_picks_barre_shape():
    assert chord_voicing("G", hand=4) == [(0, 3), (1, 5), (2, 5), (3, 4), (4, 3), (5, 3)]


def test_a_major_barre_at_fifth_fret():
    assert chord_voicing("A", hand=5.5) == [(0, 5), (1, 7), (2, 7), (3, 6), (4, 5), (5, 5)]


def test_chord_with_no_open_shape():
    assert chord_voicing("Bm") == [(1, 2), (2, 4), (3, 4), (4, 3), (5, 2)]


def test_unknown_chord_gives_none():
    assert chord_voicing("Gdim") is None