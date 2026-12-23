"""End-to-end check: mixed_01 video -> the exact tab we know is right."""

from scripts.pipeline import video_to_tab

VIDEO = "assets/test_video/mixed_01_clean.mov"
AUDIO = "assets/test_video/mixed_01.wav"
NUT = (1662, 785)       # clicks saved from the website, in real video pixels
FRET_12 = (896, 908)

# (label, positions) for everything played in mixed_01, in order.
# Strings: 0 = low E ... 5 = high e.
EXPECTED = [
    ("E3", [(2, 2)]),                                          # D string, fret 2
    ("A3", [(3, 2)]),                                          # G string, fret 2
    ("E5", [(0, 0), (1, 2), (2, 2)]),                          # power chord
    ("E",  [(0, 0), (1, 2), (2, 2), (3, 1), (4, 0), (5, 0)]),  # open E
    ("G3", [(3, 0)]),                                          # open G string
    ("Am", [(1, 0), (2, 2), (3, 2), (4, 1), (5, 0)]),          # open Am
    ("A + C#", [(3, 2), (4, 2)]),                              # double stop
]


def test_mixed_01_gives_the_known_tab():
    results = video_to_tab(VIDEO, AUDIO, NUT, FRET_12)
    got = [(r["label"], r["positions"]) for r in results]
    assert got == EXPECTED
    


def test_right_handed_setting_finds_the_hand_almost_always():
    results = video_to_tab(VIDEO, AUDIO, NUT, FRET_12)
    guesses = [r["label"] for r in results if r["hand"] is None]
    assert len(guesses) <= 1 


def test_wrong_hand_setting_warns_about_guesses():
    warnings = []
    video_to_tab(VIDEO, AUDIO, NUT, FRET_12, warnings=warnings, left_handed=True)   # mixed_01 is right-handed
    assert any("fretting hand wasn't found" in w for w in warnings)