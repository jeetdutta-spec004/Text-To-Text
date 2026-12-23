# Text-to-Speech Application (React + FastAPI)

Needs Python 3.9+, Node.js 20.19+ (or 22.12+) and an internet connection.

## Run the backend (terminal 1)
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    cd backend
    uvicorn main:app --reload

## Run the frontend (terminal 2)
    cd frontend
    npm install
    npm run dev

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Server check |
| GET | /api/voices | Voices and character limit |
| POST | /api/tts | Body: {"text": "Hello", "language": "en-IN", "voice": "en-IN-NeerjaNeural"} |

Errors return {"success": false, "error": "..."} with status 400, 415, 429 or 503.

## Speech service
Uses `edge-tts`: free with no API key, but it is an unofficial client for
Microsoft Edge's voices and can stop working. For production, replace
`backend/services/tts_service.py` with Azure, Google or Amazon Polly and keep keys in `.env`.

## Deployment
On the frontend host set VITE_API_URL to the backend address. On the backend host set
ALLOWED_ORIGINS to the frontend address. Start command (from backend/):
`uvicorn main:app --host 0.0.0.0 --port $PORT`
