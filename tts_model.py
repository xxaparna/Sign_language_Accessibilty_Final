import os
import sys
import json

ASL_FOLDER = os.path.join("sign_language_data", "datasets", "asl_alphabet")

def load_transcription(path: str = "transcription.txt") -> str:
    if not os.path.exists(path):
        print("Error: transcription.txt not found.", file=sys.stderr)
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        print("Warning: transcription.txt is empty.", file=sys.stderr)
    return text

def word_to_letters(word: str) -> list:
    """Break a word into letters and map each to its ASL image path."""
    letters = []
    for ch in word.lower():
        if ch.isalpha():
            img_path = os.path.join(ASL_FOLDER, f"{ch}.png")
            letters.append({
                "letter": ch.upper(),
                "image_file": f"{ch}.png",
                "found": os.path.exists(img_path)
            })
    return letters

def text_to_sign_mapping(text: str) -> list:
    """Convert full transcription text into word+letter mapping."""
    words = text.split()
    result = []
    for word in words:
        clean = ''.join(c for c in word if c.isalpha())
        if not clean:
            continue
        result.append({
            "word": clean,
            "letters": word_to_letters(clean)
        })
    return result

if __name__ == "__main__":
    text = load_transcription()
    mapping = text_to_sign_mapping(text)
    print(json.dumps({
        "transcription": text,
        "word_count": len(mapping),
        "words": mapping
    }))