import sys
import os
import json
import subprocess

def run_stt(video_path: str) -> str:
    result = subprocess.run(
        [sys.executable, "stt_model.py", video_path],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"STT failed: {result.stderr}")
    return json.loads(result.stdout.strip())["transcription"]

def run_tts() -> dict:
    result = subprocess.run(
        [sys.executable, "tts_model.py"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"TTS failed: {result.stderr}")
    return json.loads(result.stdout.strip())

def generate_translation(video_path: str) -> dict:
    print(f"[Pipeline] Processing: {video_path}", file=sys.stderr)
    transcription = run_stt(video_path)
    print(f"[Pipeline] Transcription: {transcription}", file=sys.stderr)
    tts_result = run_tts()
    print(f"[Pipeline] Mapped {tts_result['word_count']} words", file=sys.stderr)

    return {
        "success": True,
        "transcription": transcription,
        "word_count": tts_result["word_count"],
        "words": tts_result["words"]
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_translation.py <video_path>", file=sys.stderr)
        sys.exit(1)

    video_path = sys.argv[1]
    if not os.path.exists(video_path):
        print(f"Error: File not found: {video_path}", file=sys.stderr)
        sys.exit(1)

    result = generate_translation(video_path)
    print(json.dumps(result))