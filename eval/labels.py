"""What was actually played in every test recording: the answers the scoreboard checks against.

Audio: the notes and chords in order, named the way the app names them
("E3" for a note, "Am" for a chord, "A + C#" for notes that aren't a known chord).

Video: the same, plus where each was played as (string, fret) pairs
(strings: 0 = low E ... 5 = high e) and the two clicks used for it.
A video without saved clicks is only scored on its audio.
"""

AUDIO = {
    "assets/test_audio/single_note_01.wav": ["E2"],                    # open low E
    "assets/test_audio/single_note_02.wav": ["A2"],                    # open A
    "assets/test_audio/single_note_03.wav": ["D3"],                    # open D
    "assets/test_audio/single_note_04.wav": ["A2"],                    # low E, fret 5
    "assets/test_audio/chord_01.wav": ["E"],                           # open E
    "assets/test_audio/chord_02.wav": ["Am"],                          # open A minor
    "assets/test_audio/chord_03.wav": ["D"],                           # open D
    "assets/test_audio/chord_E.wav": ["E"],
    "assets/test_audio/chord_Em.wav": ["Em"],
    "assets/test_audio/melody_01.wav": ["F#3", "A3", "E3", "G#3"],
    "assets/test_audio/silence_01.wav": [],                            # nothing played
    "assets/test_video/melody_01.wav": ["F#3", "A3", "E3", "G#3"],
    "assets/test_video/mixed_01.wav": ["E3", "A3", "E5", "E", "G3", "Am", "A + C#"],
    "assets/test_video/speed_01.wav": ["F#3", "A3", "E3", "G#3"],      # fast and quiet

    # chord test set (one strum each, recorded 12/24)
    "assets/test_chords/chord_A.wav": ["A"],
    "assets/test_chords/chord_Am.wav": ["Am"],
    "assets/test_chords/chord_Bm.wav": ["Bm"],
    "assets/test_chords/chord_C.wav": ["C"],
    "assets/test_chords/chord_D.wav": ["D"],
    "assets/test_chords/chord_Dm.wav": ["Dm"],
    "assets/test_chords/chord_E.wav": ["E"],
    "assets/test_chords/chord_Em.wav": ["Em"],
    "assets/test_chords/chord_F.wav": ["F"],
    "assets/test_chords/chord_G.wav": ["G"],
}

VIDEO = {
    "mixed_01": {
        "video": "assets/test_video/mixed_01_clean.mov",
        "audio": "assets/test_video/mixed_01.wav",
        "nut": (1662, 785),
        "fret_12": (896, 908),
        "played": [
            ("E3", [(2, 2)]),
            ("A3", [(3, 2)]),
            ("E5", [(0, 0), (1, 2), (2, 2)]),
            ("E", [(0, 0), (1, 2), (2, 2), (3, 1), (4, 0), (5, 0)]),
            ("G3", [(3, 0)]),
            ("Am", [(1, 0), (2, 2), (3, 2), (4, 1), (5, 0)]),
            ("A + C#", [(3, 2), (4, 2)]),
        ],
    },
}
