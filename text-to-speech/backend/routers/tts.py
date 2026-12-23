import logging
from fastapi import APIRouter, Depends, HTTPException, Request
from config import MAX_CHARS
from schemas.tts_schema import TTSRequest
from services import tts_service
from utils.rate_limit import rate_limit

router = APIRouter(prefix="/api")

async def load_voices():
    try:
        return await tts_service.get_voices()
    except Exception:
        logging.exception("Could not load voices")
        raise HTTPException(503, "The speech service is unavailable. Try again shortly.")

@router.get("/health")
def health():
    return {"status": "ok"}

@router.get("/voices")
async def voices():
    return {"voices": await load_voices(), "max_chars": MAX_CHARS}

@router.post("/tts", dependencies=[Depends(rate_limit)])
async def tts(body: TTSRequest, request: Request):
    if not request.headers.get("content-type", "").startswith("application/json"):
        raise HTTPException(415, "Content-Type must be application/json.")
    text = "".join(c for c in body.text if c.isprintable() or c in "\n\t").strip()
    if not text:
        raise HTTPException(400, "Enter some text first.")
    if len(text) > MAX_CHARS:
        raise HTTPException(400, f"Text must be {MAX_CHARS} characters or fewer.")
    voice = next((v for v in await load_voices() if v["name"] == body.voice), None)
    if not voice:
        raise HTTPException(400, "That voice is not available.")
    if voice["language"] != body.language:
        raise HTTPException(400, "That voice does not match the selected language.")
    try:
        filename = await tts_service.synthesize(text, voice["name"])
    except Exception:
        logging.exception("Speech generation failed")
        raise HTTPException(503, "Could not generate speech. Check that the text matches the language.")
    return {"success": True, "audio_url": f"/audio/{filename}"}
