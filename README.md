# Tab Translator
 
Tab Translator turns a video of you playing guitar into a tab (tablature: notation that shows which string and fret to play), using both the audio and the video. Instead of writing a tab out note by note, you just play it once and record it. It's made to speed up the process of writing tabs, whether for your own song or a new tab for an existing one.

<details>
<summary>New to guitar? Here are a few extra definitions.</summary>

- String / fret: 6 strings, numbered 1 (thinnest) to 6 (thickest). Pressing behind fret 5 raises a string's note by 5 half-steps. Fret 0 means "open" (not pressed).
- Nut / 12th fret: the nut is the top of the neck before the headstock, 12th fret is an octave up on the string
and is typically denoted by two dots on the guitar. The app uses these points as a ruler.
- Tab: one horizontal line per string, numbers are frets, a column of numbers is a chord:

'''
e|--------0-|
B|--------0-|
G|--------1-|
D|-2------2-|
A|----12--2-|
E|--------0-|
'''

</details>
 
## How it works
 
Audio: what you played. Tab Translator uses [basic-pitch](https://github.com/spotify/basic-pitch) (Spotify's note-detection model) to identify the notes that were played. Notes are then filtered to keep only the real notes that you played, dropping quiet noise and harmonics. Notes that ring together are grouped and named as chords (E, Am, F, ect.) so chords work too!
 
Video: where you played it. Almost every very note can be played in more than one place on the guitar. For example the A on the 5th string, open, is the same note as the 6th string, 5th fret. So the audio alone can't project where you played a note. That's where the video comes in. You click the nut (where the fretboard meets the headstock) and the 12th fret on the first frame. OpenCV point tracking (optical flow) then follows the guitar as it moves, and [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) finds where your fretting hand is relative to the frets. 
 
Putting them together: For each note or chord, the app picks the most likely string and fret. Each note is then placed by identifying a spot the note/chord can be played closest to your hand. Then it writes it all out as a tab.
 
## How to run it

You need Python 3.12 and [ffmpeg](https://ffmpeg.org/) (`brew install ffmpeg` on a Mac).

```bash
git clone https://github.com/Lidagolo/Tab-Translator.git
cd Tab-Translator
python3.12 -m venv .venv
source .venv/bin/activate
pip install --no-deps -r requirements-lock.txt
uvicorn web.server:app
```

Then open http://127.0.0.1:8000, upload a video, click the nut and the 12th fret, and press Make tab. Wait 10-30 seconds and get back your translation!

To try it out, use assets/test_video/mixed_01_clean.mov. (This video has the most variety of single notes, chords, and power chords, so it shows off everything the app can do.)

(`--no-deps` means "install exactly these versions and nothing else." It's needed because basic-pitch asks for an old version of TensorFlow that doesn't work on Python 3.12. The app uses basic-pitch's ONNX model instead, so TensorFlow isn't needed, and every package the app does need is already in the list.)
 
## Recording tips
 
- Keep the camera steady and held sideways
- Keep the guitar in frame, preferably from the headstock to the pickups
- Record in a well-lit room where the guitar is clearly visible
- Face the guitar towards the camera and try to minimize tilting
- Play loud enough for the audio to be clear
- Wait a second before you start, and play slightly slower for a more accurate tab

## How well it works
 
There's a scoreboard (`python -m eval.score`) that checks the app against recordings where the right answer is known. Right now:
 
- Notes and chords named right: 36 of 38
- Extra notes or chords that weren't played: 6 
- Notes placed on the right string and fret (test video): 7 of 7
 
The tests (`python -m pytest`) checks the music theory, audio filters, web server, and all other coded parts. It ensures the code is always working properly and nothing is broken.

## What it can't do yet
 
- **Guitar in standard tuning only.** Bass and other tunings aren't supported yet.
- **Quiet recordings** tend to pick up background noise as extra notes, so the page warns you when a recording is too quiet.
- **If the guitar leaves the frame** or gets covered, later notes may land on the wrong fret, so the page tells you when this happens.
- **If your hand isn't visible**, the fret is a best guess, and it's marked with a **?**.
 
## Coming later
 
- **Bass and other tunings.**
- **Transpose:** type in a song's chords, change the first chord, and the rest shift to match.
- **Live mode:** shows which note or chord you're playing as you play it, to help with learning music theory.
 
## Project layout
 
```
fretvision/   music theory (notes, intervals, chords, fretboard) and drawing the tab
scripts/      the audio and video steps, and pipeline.py, which runs them all
web/          the website (server.py and index.html)
eval/         the scoreboard: the known answers and the grader
tests/        the tests
assets/       test recordings, photos, and the hand-tracking model
```
