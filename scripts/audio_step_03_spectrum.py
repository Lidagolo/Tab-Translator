"""
step 3: plot the frequency spectrum of an audio clip
takes an FFT of a slice of the audio slowing amplitude
at each frequency. a single note should a spike
"""

import librosa
import numpy as np
import matplotlib.pyplot as plt

INPUT_PATH = "assets/test_audio/single_note_01.wav"
OUTPUT_PATH = "debug_output/step_03_spectrum.png"

# Analyze a 1-second slice starting 1 second in.
# Skip the initial silence and pluck-transient; get clean sustained tone.
# this is for testing single note 1
SLICE_START_SEC = 1.5
SLICE_LENGTH_SEC = 1.0

# Load

samples, sample_rate = librosa.load(INPUT_PATH, sr=None, mono=True)
print(f"Loaded {len(samples):,} samples at {sample_rate} Hz")

# Slice

start_idx = int(SLICE_START_SEC * sample_rate)
end_idx = int((SLICE_START_SEC + SLICE_LENGTH_SEC) * sample_rate)
slice_samples = samples[start_idx:end_idx]
print(f"Analyzing samples {start_idx:,} to {end_idx:,} "
      f"({SLICE_START_SEC}s to {SLICE_START_SEC + SLICE_LENGTH_SEC}s)")

# FFT

# np.fft.rfft: real-input FFT. Returns complex numbers whose magnitudes
# are the amplitudes at each frequency.
fft_result = np.fft.rfft(slice_samples)
magnitudes = np.abs(fft_result)

# The corresponding frequencies for each FFT bin:
frequencies = np.fft.rfftfreq(len(slice_samples), d=1 / sample_rate)

print(f"FFT produced {len(magnitudes):,} frequency bins")
print(f"Frequency range: {frequencies[0]:.1f} to {frequencies[-1]:.1f} Hz")

# plot

# Only care about frequencies up to about 1000 Hz for guitar/bass.
# Above that is mostly harmonics and noise
MAX_DISPLAY_FREQ = 1000
mask = frequencies < MAX_DISPLAY_FREQ

# building graph
plt.figure(figsize=(14, 5))
plt.plot(frequencies[mask], magnitudes[mask], linewidth=0.8)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude")
plt.title(f"Spectrum: {INPUT_PATH} (slice {SLICE_START_SEC}-{SLICE_START_SEC + SLICE_LENGTH_SEC}s)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_PATH, dpi=100)
plt.close()

print(f"saved plot to {OUTPUT_PATH}")

# print peaks

# The frequency with maximum magnitude (often the fundamental) but not always
# (sometimes a harmonic is louder) - proper pitch dectection done later
peak_idx = np.argmax(magnitudes[mask])
peak_freq = frequencies[mask][peak_idx]
print(f"\nStrongest frequency in slice: {peak_freq:.1f} Hz")
print(f"For reference, open low E is 82.41 Hz")
