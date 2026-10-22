from fretvision.fusion import hand_fret, choose_position

# Audio's candidates for F#3: (string, fret)
F_SHARP_3 = [(0, 14), (1, 9), (2, 4)]


def test_hand_fret_averages_fingers_ignoring_thumb():
    frets = {"thumb": 100.0, "index": 8.0, "middle": 9.0, "ring": 10.0, "pinky": 11.0}
    assert hand_fret(frets) == 9.5

def test_choose_fret_9_photo():
    assert choose_position(F_SHARP_3, 9.82) == (1, 9)

def test_choose_fret_4_photo():
    assert choose_position(F_SHARP_3, 4.1) == (2, 4)

def test_hand_near_highest_candidate():
    assert choose_position(F_SHARP_3, 13.5) == (0, 14)

def test_single_candidate_always_chosen():
    assert choose_position([(3, 2)], 12.0) == (3, 2)

def test_no_candidates_returns_none():
    assert choose_position([], 5.0) is None

A3 = [(0, 17), (1, 12), (2, 7), (3, 2)]

def test_no_hand_uses_previous_note():
    # previous note at fret 9 -> stay nearby: fret 7
    assert choose_position(A3, hand_fret=None, previous=(1, 9)) == (2, 7)

def test_no_hand_no_previous_picks_lowest_fret():
    assert choose_position(A3, hand_fret=None, previous=None) == (3, 2)

def test_hand_wins_over_previous():
    # hand clearly at fret 2, even though the previous note was at fret 9
    assert choose_position(A3, hand_fret=2.2, previous=(1, 9)) == (3, 2)

def test_tie_prefers_lower_fret():
    # previous at fret 7: frets 5 and 9 are both 2 away -> fret 5
    assert choose_position([(1, 9), (3, 5)], hand_fret=None, previous=(2, 7)) == (3, 5)
