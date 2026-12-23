from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from config import AUDIO_DIR, ORIGINS
from routers.tts import router

app = FastAPI(title="Text-to-Speech API")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

def error(status, message):
    return JSONResponse({"success": False, "error": message}, status)

@app.exception_handler(HTTPException)
async def http_error(_, exc):
    return error(exc.status_code, exc.detail)

@app.exception_handler(RequestValidationError)
async def invalid(_, exc):
    return error(400, "Invalid request. Send text, language and voice as JSON.")

app.include_router(router)
app.mount("/audio", StaticFiles(directory=AUDIO_DIR), name="audio")
