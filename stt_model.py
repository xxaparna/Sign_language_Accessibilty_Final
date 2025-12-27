import sys

# Simple STT stub: writes a transcription file and prints a message
if __name__ == "__main__":
    video_url = sys.argv[1] if len(sys.argv) > 1 else "test_video"
    with open("transcription.txt", "w", encoding="utf-8") as f:
        f.write("This is a test transcription generated from: {}".format(video_url))
    print("STT stub: transcription.txt written")
