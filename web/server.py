"""Tab Translator web server: upload a video, click two points, get a tab."""

import shutil
import subprocess
import time
import uuid
from pathlib import Path

import cv2
import librosa
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from fretvision.tab import render_tab, describe_position
from scripts.pipeline import first_frame, video_to_tab, tab_columns

ROOT = Path(__file__).resolve().parent.parent   # the guitar-bass folder
UPLOADS = ROOT / "outputs" / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)

KEEP_UPLOADS_HOURS = 1   # delete old uploads after amount of time
app = FastAPI()


def delete_old_uploads(max_age_hours=KEEP_UPLOADS_HOURS):
    """Delete upload folders older than max_age_hours, so people's videos aren't kept forever."""
    cutoff = time.time() - max_age_hours * 3600
    for folder in UPLOADS.iterdir():
        if folder.is_dir() and folder.stat().st_mtime < cutoff:
            shutil.rmtree(folder)


def extract_audio(video_path, wav_path):
    """Pull the audio out of the video as a .wav (with no metadata, so no GPS)."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video_path),
                    "-vn", "-map_metadata", "-1", str(wav_path)], check=True)

QUIET_PEAK_DB = -28   # good recordings peak around -18 to -23 dB; speed_01 (too quiet) peaked at -32


def quiet_warning(wav_path):
    """A warning message if the recording is too quiet to trust, otherwise None."""
    audio, _ = librosa.load(str(wav_path), sr=None, mono=True)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    peak_db = 20 * np.log10(peak) if peak > 0 else -120.0
    if peak_db < QUIET_PEAK_DB:
        return ("This recording is very quiet, so the tab may include extra notes. "
                "Try recording with the phone closer to the guitar.")
    return None

def job_folder(job):
    """The folder for one upload. Only allow simple ids, so nobody can ask for other files."""
    if not job.isalnum():
        raise HTTPException(400, "bad job id")
    folder = UPLOADS / job
    if not folder.exists():
        raise HTTPException(404, "no such upload")
    return folder


def shape_text(positions):
    """Chord-chart style, low E first: [(1,0),(2,2),(3,2),(4,1),(5,0)] -> 'x 0 2 2 1 0'."""
    frets = dict(positions)
    return " ".join(str(frets[s]) if s in frets else "x" for s in range(6))


class Clicks(BaseModel):
    job: str
    nut: list[float]       # [x, y] in real video pixels
    fret_12: list[float]
    left_handed: bool = False   # True: the fretting hand is the player's right hand


@app.get("/")
def home():
    """The web page."""
    return FileResponse(Path(__file__).parent / "index.html")


@app.post("/upload")
async def upload(video: UploadFile = File(...)):
    """Save the video, pull out its audio, save its first frame. Returns a job id."""
    delete_old_uploads()
    job = uuid.uuid4().hex[:8]
    folder = UPLOADS / job
    folder.mkdir()
    video_path = folder / ("video" + (Path(video.filename).suffix or ".mov"))
    video_path.write_bytes(await video.read())

    try:
        frame = first_frame(str(video_path))
    except ValueError:                       # no picture: not a video file
        shutil.rmtree(folder)
        raise HTTPException(400, "Couldn't read this file as a video. Try a .mov or .mp4 from your phone.")
    try:
        extract_audio(video_path, folder / "audio.wav")
    except subprocess.CalledProcessError:    # ffmpeg found no sound to pull out
        shutil.rmtree(folder)
        raise HTTPException(400, "This video has no sound. Tab Translator needs the audio to hear the notes.")

    cv2.imwrite(str(folder / "first.jpg"), frame)
    return {"job": job, "warning": quiet_warning(folder / "audio.wav")}


@app.get("/frame/{job}")
def frame(job: str):
    """The first frame, for the user to click the nut and 12th fret on."""
    return FileResponse(job_folder(job) / "first.jpg")


@app.post("/tab")
def tab(clicks: Clicks):
    """Run the whole pipeline and return the tab plus one line per note or chord."""
    folder = job_folder(clicks.job)
    video_path = next(folder.glob("video.*"))
    nut = tuple(round(v) for v in clicks.nut)
    fret_12 = tuple(round(v) for v in clicks.fret_12)

    warnings = []
    results = video_to_tab(str(video_path), str(folder / "audio.wav"), nut, fret_12,
                        warnings=warnings, left_handed=clicks.left_handed)
    return {
        "warnings": warnings,
        "tab": render_tab(tab_columns(results)),
        "notes": [{"time": round(r["time"], 2),
                   "note": r["label"],
                   "guess": r["guess"],
                   "where": (describe_position(r["positions"][0]) if r["kind"] == "note"
                             else shape_text(r["positions"]))}
                  for r in results if r["positions"]],
    }
