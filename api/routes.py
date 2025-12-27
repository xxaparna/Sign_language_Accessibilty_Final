from fastapi import APIRouter, Request, HTTPException
import os
import shutil
import base64
import logging
import re

router = APIRouter()
logger = logging.getLogger(__name__)


# Test Route
@router.get("/test")
def test_api():
    return {"message": "API is working!"}


# Speech-to-Text Endpoint (accepts JSON with base64 file content)
@router.post("/stt")
async def speech_to_text(request: Request):
    """Accepts JSON: {"filename": "name.wav", "content_b64": "..."}
    This avoids FastAPI multipart dependency during import time.
    """
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    filename = data.get("filename")
    content_b64 = data.get("content_b64")

    if not filename or not content_b64:
        return {"text": "Transcribed text will appear here.", "note": "Provide filename and content_b64 for file uploads."}

    os.makedirs("temp", exist_ok=True)
    file_path = os.path.join("temp", filename)
    try:
        with open(file_path, "wb") as f:
            f.write(base64.b64decode(content_b64))
    except Exception as e:
        logger.exception("Failed to write uploaded file")
        raise HTTPException(status_code=500, detail="Failed to save file")

    # TODO: Call AI model for speech-to-text conversion using saved file
    return {"text": "Transcribed text will appear here.", "saved_to": file_path}


# Text-to-Sign Animation Endpoint (accepts JSON)
@router.post("/text-to-sign")
async def text_to_sign(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    text = data.get("text")
    if not text:
        raise HTTPException(status_code=400, detail="Missing 'text' field")

    # Demo: return a simple translation with sign animation placeholder
    words = text.lower().split()
    sign_sequence = " → ".join([f"[{word.upper()}]" for word in words])
    
    return {
        "success": True,
        "original_text": text,
        "sign_animation": sign_sequence,
        "message": f"✅ Translated {len(words)} word(s) to sign language"
    }


# Video Data Processing Endpoint (accepts JSON with base64 video)
@router.post("/video-data")
async def process_video(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    filename = data.get("filename")
    content_b64 = data.get("content_b64")

    if not filename or not content_b64:
        raise HTTPException(status_code=400, detail="Provide filename and content_b64")

    os.makedirs("temp", exist_ok=True)
    file_path = os.path.join("temp", filename)
    try:
        # Accept data URLs (data:<mime>;base64,<data>)
        if isinstance(content_b64, str) and content_b64.startswith("data:"):
            content_b64 = content_b64.split(',', 1)[1]

        # Remove whitespace/newlines that may have been introduced during transport
        content_b64 = re.sub(r"\s+", "", content_b64)

        # Convert URL-safe base64 to standard base64
        content_b64 = content_b64.replace('-', '+').replace('_', '/')

        # Save a short sample for debugging
        try:
            os.makedirs("temp", exist_ok=True)
            with open(os.path.join("temp", "base64_sample.txt"), "w", encoding="utf-8") as sfile:
                sfile.write(content_b64[:200])
        except Exception:
            logger.exception("Could not write base64 sample for debugging")

        # Pad base64 string to multiple of 4
        missing_padding = len(content_b64) % 4
        if missing_padding:
            content_b64 += '=' * (4 - missing_padding)

        # Try decode; if it fails, try URL-unquoting then decode
        try:
            decoded = base64.b64decode(content_b64)
        except Exception:
            try:
                import urllib.parse
                maybe = urllib.parse.unquote_plus(content_b64)
                maybe = re.sub(r"\s+", "", maybe).replace('-', '+').replace('_', '/')
                missing_padding = len(maybe) % 4
                if missing_padding:
                    maybe += '=' * (4 - missing_padding)
                decoded = base64.b64decode(maybe)
            except Exception as e2:
                logger.exception("Base64 decode failed")
                raise HTTPException(status_code=500, detail=f"Base64 decode failed: {str(e2)}")

        with open(file_path, "wb") as f:
            f.write(decoded)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Failed to write uploaded video")
        raise HTTPException(status_code=500, detail=f"Failed to save video file: {str(e)}")

    # TODO: Call utility functions for video processing
    return {"message": "Video processing completed", "saved_to": file_path}
