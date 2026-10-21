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
