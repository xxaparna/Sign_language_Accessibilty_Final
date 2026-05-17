import sys
import os
import json

# Add ffmpeg to PATH so Whisper can find it internally
FFMPEG_DIR = r"C:\Program Files\KMPlayer 64X\LAVFilters64"
os.environ["PATH"] = FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")

# Add the models path so we can import the real SpeechToText class
sys.path.insert(0, os.path.join("sign_language_data", "models"))
from stt import SpeechToText

FFMPEG_PATH = r"C:\Program Files\KMPlayer 64X\LAVFilters64\ffmpeg.exe"

def transcribe(video_path: str) -> str:
    stt = SpeechToText(
        model_size="base",
        ffmpeg_path=FFMPEG_PATH,
        language="en"
    )
    try:
        _, transcript_text = stt.transcribe_video(video_path)
        if not transcript_text:
            print("Error: Transcription returned empty.", file=sys.stderr)
            sys.exit(1)

        with open("transcription.txt", "w", encoding="utf-8") as f:
            f.write(transcript_text)

        return transcript_text
    finally:
        stt.cleanup()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python stt_model.py <video_path>", file=sys.stderr)
        sys.exit(1)

    video_path = sys.argv[1]
    if not os.path.exists(video_path):
        print(f"Error: File not found: {video_path}", file=sys.stderr)
        sys.exit(1)

    text = transcribe(video_path)
    print(json.dumps({"transcription": text}))