import time
import uuid
import edge_tts
from config import AUDIO_DIR

LANGUAGES = {"en", "hi", "gu", "mr", "es", "fr", "de"}
_voices = []

async def get_voices():
    global _voices
    if not _voices:
        _voices = [
            {"name": v["ShortName"], "language": v["Locale"], "gender": v["Gender"]}
            for v in await edge_tts.list_voices()
            if v["Locale"].split("-")[0] in LANGUAGES
        ]
    return _voices

def remove_old_files(max_age=3600):
    for f in AUDIO_DIR.glob("*.mp3"):
        if time.time() - f.stat().st_mtime > max_age:
            f.unlink(missing_ok=True)

async def synthesize(text: str, voice: str) -> str:
    remove_old_files()
    filename = f"{uuid.uuid4().hex}.mp3"
    await edge_tts.Communicate(text, voice).save(str(AUDIO_DIR / filename))
    return filename
