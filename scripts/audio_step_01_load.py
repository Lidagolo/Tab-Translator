"""
step 1: load the audi file and info
confirm that the recording can be read but is not yet prosessed
"""

import librosa

INPUT_PATH = "assets/test_audio/single_note_01.wav"

# Load

# librosa.load returns (audio_samples, sample_rate).
# By default it resamples to 22050 Hz. Pass sr=None to keep the original.
# Passing mono=True (default) mixes stereo down to a single channel.
print(f"Loading {INPUT_PATH}...")
samples, sample_rate = librosa.load(INPUT_PATH, sr=None, mono=True)

# info

duration_sec = len(samples) / sample_rate

print(f"Sample rate:    {sample_rate} Hz")
print(f"Number of samples: {len(samples):,}")
print(f"Duration:       {duration_sec:.2f} seconds")
print(f"Data type:      {samples.dtype}")
print(f"Sample range:   {samples.min():.3f} to {samples.max():.3f}")
