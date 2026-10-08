"""
step 2: plot thr waveform on audio file
loads th audio and saves a plot fo the amplitute overtime
represent the note as a shape to confirm signal
"""

import librosa
import numpy as np
import matplotlib.pyplot as plt

INPUT_PATH = "assets/test_audio/single_note_01.wav"
OUTPUT_PATH = "debug_output/step_02_waveform.png"

# Load

print(f"Loading {INPUT_PATH}...")
samples, sample_rate = librosa.load(INPUT_PATH, sr=None, mono=True)

# Build axis

# We want the x-axis to be seconds
# np.arange creates [0, 1, 2, ..., N-1]; divide by sample_rate to get seconds.
times = np.arange(len(samples)) / sample_rate

# Plot

# Make a figure :)
plt.plot(times, samples, linewidth=0.5)
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude")
plt.title(f"Waveform: {INPUT_PATH}")
plt.grid(True, alpha=0.3)
plt.tight_layout()

# Save (don't display)
plt.savefig(OUTPUT_PATH, dpi=100)
plt.close()

print(f"Saved plot to {OUTPUT_PATH}")
