# Tab Translator
 
Tab Translator turns a video of you playing guitar into tab, using both the audio and the video. Instead of writing a tab out note by note, you just play it once and record it. It's made to speed up writing tabs, whether for your own song or a new tab for an existing one.
 
## How it works
 
**Audio: what you played.** [basic-pitch](https://github.com/spotify/basic-pitch) (Spotify's note-detection model), plus some filtering, pulls the notes out of the recording. Notes that ring together are named as chords (E, Am, F, ...), so chords work too!
 
**Video: where you played it.** Every note can be played in more than one place on the guitar (the A on the 5th string, open, is the same note as the 6th string, 5th fret), so the audio alone can't tell where you played it. That's where the video comes in. You click the nut and the 12th fret on the first frame, OpenCV point tracking (optical flow) follows the guitar as it moves, and [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) finds where your fretting hand is relative to the frets.
 
**Putting them together.** For each note or chord, the app picks the most likely string and fret: the spot closest to your hand. Then it writes it all out as a tab.
 
## How to run it
 
You need Python 3.12 and [ffmpeg](https://ffmpeg.org/) (`brew install ffmpeg` on a Mac).
 
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --no-deps -r requirements-lock.txt
uvicorn web.server:app
```
 
Then open http://127.0.0.1:8000, upload a video, click the nut and the 12th fret, and press **Make tab**.
 
(`--no-deps` means "install exactly these versions and nothing else." It's needed because basic-pitch asks for an old version of TensorFlow that doesn't work on Python 3.12. The app uses basic-pitch's ONNX model instead, so TensorFlow isn't needed, and every package the app does need is already in the list.)
 
## Recording tips
 
- Keep the guitar in frame, preferably from the headstock to the pickups.
- Don't move the guitar around too much. A phone on a stand works best.
- Play slower for a more accurate tab.
- Record in good light and a quiet room, close enough that the guitar is easy to hear.
 
## How well it works
 
There's a scoreboard (`python -m eval.score`) that checks the app against recordings where the right answer is known. Right now:
 
| | |
|---|---|
| Notes and chords named right | 36 of 38 |
| Extra notes or chords that weren't played | 6 |
| Notes placed on the right string and fret (test video) | 7 of 7 |
 
The tests (`python -m pytest`) check that this score never gets worse.
 
## What it can't do yet
 
- **Guitar in standard tuning only.** Bass and other tunings (like drop D) aren't supported yet.
- **Quiet recordings** can pick up background noise as extra notes. The page warns you when a recording is too quiet.
- **If the guitar leaves the frame** or gets covered, later notes may land on the wrong fret. The page tells you when this happens.
- **If your hand isn't visible**, the fret is a best guess, and it's marked with a **?**.
 
## Coming later
 
- **Transpose:** type in a song's chords, change the first chord, and the rest shift to match.
- **Live mode:** shows which note or chord you're playing as you play it, to help with learning music theory.
- **Bass and other tunings.**
 
## Project layout
 
```
fretvision/   music theory (notes, intervals, chords, fretboard) and drawing the tab
scripts/      the audio and video steps, and pipeline.py, which runs them all
web/          the website (server.py and index.html)
eval/         the scoreboard: the known answers and the grader
tests/        the tests
assets/       test recordings, photos, and the hand-tracking model
```
 