from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from api.routes import router
import subprocess
import sys
import json
import logging
import os
import base64
import yt_dlp

# Make ffmpeg available globally for yt-dlp and Whisper
FFMPEG_DIR = r"C:\Program Files\KMPlayer 64X\LAVFilters64"
os.environ["PATH"] = FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")

app = FastAPI(title="Sign Language Accessibility API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ASL_FOLDER = os.path.join("sign_language_data", "datasets", "asl_alphabet")
app.mount("/asl", StaticFiles(directory=ASL_FOLDER), name="asl")

app.include_router(router)

class VideoRequest(BaseModel):
    video_path: str

class YouTubeRequest(BaseModel):
    youtube_url: str

def embed_images(output: dict) -> dict:
    """Convert image file paths to base64 data URLs."""
    for word in output.get("words", []):
        for letter in word.get("letters", []):
            img_path = os.path.join(ASL_FOLDER, letter["image_file"])
            if os.path.exists(img_path):
                with open(img_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("utf-8")
                letter["image_url"] = f"data:image/png;base64,{b64}"
            else:
                letter["image_url"] = None
    return output

def run_pipeline(video_path: str) -> dict:
    """Run the STT + TTS pipeline on a video file."""
    result = subprocess.run(
        [sys.executable, "generate_translation.py", video_path],
        capture_output=True,
        text=True,
        timeout=180
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout.strip())

@app.post("/translate/")
async def translate_video(request: VideoRequest):
    video_path = request.video_path

    if not os.path.exists(video_path):
        raise HTTPException(status_code=400, detail=f"Video file not found: {video_path}")

    try:
        output = run_pipeline(video_path)
        return embed_images(output)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Translation timed out.")
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Pipeline returned invalid JSON")
    except Exception as e:
        logger.exception("Unexpected error")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/translate-youtube/")
async def translate_youtube(request: YouTubeRequest):
    youtube_url = request.youtube_url
    logger.info(f"Downloading YouTube audio: {youtube_url}")

    os.makedirs("temp", exist_ok=True)
    output_template = os.path.join("temp", "yt_audio.%(ext)s")

    # Clean up old yt_audio files
    for f in os.listdir("temp"):
        if f.startswith("yt_audio"):
            os.remove(os.path.join("temp", f))

    try:
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_template,
            "quiet": False,
            "no_warnings": False,
            "ffmpeg_location": FFMPEG_DIR,
            # Download only first 60 seconds
            "download_ranges": yt_dlp.utils.download_range_func(None, [(0, 60)]),
            "force_keyframes_at_cuts": False,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(youtube_url, download=True)

        # Find whatever file was downloaded
        actual_path = None
        for f in os.listdir("temp"):
            if f.startswith("yt_audio"):
                actual_path = os.path.join("temp", f)
                break

        if not actual_path or not os.path.exists(actual_path):
            raise HTTPException(
                status_code=500,
                detail="Audio download failed — file not found after download."
            )

        logger.info(f"Downloaded: {actual_path} ({os.path.getsize(actual_path)} bytes)")

        output = run_pipeline(actual_path)
        return embed_images(output)

    except yt_dlp.utils.DownloadError as e:
        raise HTTPException(status_code=400, detail=f"YouTube download error: {str(e)}")
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Translation timed out.")
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Pipeline returned invalid JSON")
    except Exception as e:
        logger.exception("Unexpected error")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def home():
    return {"message": "Sign Language API is running!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)