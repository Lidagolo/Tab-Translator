import os
import time
import numpy as np
import soundfile as sf

from web.server import UPLOADS, app, delete_old_uploads, quiet_warning

def write_tone(path, amplitude):
    """One second of a plain 440 Hz tone at the given loudness (1.0 = maximum)."""
    t = np.linspace(0, 1, 22050, endpoint=False)
    sf.write(path, amplitude * np.sin(2 * np.pi * 440 * t), 22050)


def test_loud_tone_has_no_warning(tmp_path):
    path = tmp_path / "loud.wav"
    write_tone(path, 0.1)            # peaks at -20 dB
    assert quiet_warning(path) is None


def test_quiet_tone_gets_warning(tmp_path):
    path = tmp_path / "quiet.wav"
    write_tone(path, 0.02)           # peaks at -34 dB
    assert quiet_warning(path) is not None


def test_real_recordings():
    assert quiet_warning("assets/test_video/mixed_01.wav") is None
    assert quiet_warning("assets/test_video/speed_01.wav") is not None


def test_old_uploads_are_deleted_and_new_ones_kept():
    old, new = UPLOADS / "testold1", UPLOADS / "testnew1"
    old.mkdir(exist_ok=True)
    new.mkdir(exist_ok=True)
    two_hours_ago = time.time() - 2 * 3600
    os.utime(old, (two_hours_ago, two_hours_ago))   # pretend it was uploaded 2 hours ago

    delete_old_uploads(max_age_hours=1)

    assert not old.exists()
    assert new.exists()
    new.rmdir()