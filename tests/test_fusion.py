import pytest
from fretvision.fusion import hand_fret, choose_position, fret_position
from fretvision.fusion import hand_fret, choose_position
from fretvision.fusion import hand_fret, choose_position, fret_position, string_position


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

NUT, FRET_12 = (0, 0), (100, 0)


def test_point_at_nut_is_fret_0():
    assert fret_position((0, 0), NUT, FRET_12) == pytest.approx(0)

def test_point_at_fret_12_is_fret_12():
    assert fret_position((100, 0), NUT, FRET_12) == pytest.approx(12)

def test_halfway_in_pixels_is_about_fret_5():
    # frets get closer together, so half the distance to fret 12 is NOT fret 6
    assert fret_position((50, 0), NUT, FRET_12) == pytest.approx(4.98, abs=0.01)

def test_distance_off_the_neck_line_does_not_matter():
    # a fingertip slightly above or below the line, at the same spot along the neck
    on_line = fret_position((50, 0), NUT, FRET_12)
    off_line = fret_position((50, 20), NUT, FRET_12)
    assert off_line == pytest.approx(on_line)

def test_hand_fret_ignores_one_wild_finger():
    frets = {"thumb": 0.0, "index": 1.2, "middle": 1.5, "ring": 1.8, "pinky": -2.5}
    assert hand_fret(frets) == pytest.approx(1.35)

def test_point_past_the_bridge_does_not_crash():
    # t = 2.5: beyond where the string ends
    assert fret_position((250, 0), NUT, FRET_12) == float("inf")

def test_low_e_at_the_nut():
    assert string_position((0, 5.5), NUT, FRET_12) == pytest.approx(0)

def test_high_e_at_the_nut():
    assert string_position((0, -5.5), NUT, FRET_12) == pytest.approx(5)

def test_centre_of_neck_is_between_d_and_g():
    assert string_position((0, 0), NUT, FRET_12) == pytest.approx(2.5)

def test_strings_spread_out_further_up_the_neck():
    # at fret 12 (t = 1) the spread is 0.135 * 100 = 13.5 px, so low E is at +6.75
    assert string_position((100, 6.75), NUT, FRET_12) == pytest.approx(0)

def test_works_on_a_tilted_neck():
    # same as the low-E test, but the neck points straight down the image
    assert string_position((-5.5, 0), (0, 0), (0, 100)) == pytest.approx(0)

def test_bass_has_four_strings():
    # bass spacing: 0.07 at the nut -> 7 px, so the highest string (G, index 3) is at -3.5
    assert string_position((0, -3.5), NUT, FRET_12,
                           num_strings=4, spread=(0.07, 0.13)) == pytest.approx(3)
    