# Simple TTS/TT-Sign stub: reads `transcription.txt` and returns a placeholder filename
import os

if __name__ == "__main__":
    if not os.path.exists("transcription.txt"):
        print("Error: transcription.txt not found.")
        raise SystemExit(1)

    # In a real pipeline this would generate a video; here we just echo a fake filename
    print("sign_language_video_stub.mp4")
