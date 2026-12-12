"""Local speech-to-text Web UI with mlx-whisper."""

import asyncio
import logging
from pathlib import Path
from tempfile import NamedTemporaryFile

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, PlainTextResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

HF_REPO = "mlx-community/whisper-turbo"
LANGUAGE = "ja"
HOST = "127.0.0.1"
PORT = 7860
MAX_BYTES = 100 * 1024 * 1024

app = FastAPI(openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=[HOST])
busy = asyncio.Lock()


@app.get("/")
async def index():
    return FileResponse(
        Path(__file__).with_name("index.html"),
        headers={"X-Frame-Options": "DENY"},
    )


def transcribe(audio: str) -> str:
    import mlx_whisper

    return mlx_whisper.transcribe(audio, path_or_hf_repo=HF_REPO, language=LANGUAGE)[
        "text"
    ]


@app.post("/transcribe", response_class=PlainTextResponse)
async def upload(request: Request):
    if request.headers.get("origin") != f"http://{HOST}:{PORT}":
        raise HTTPException(403, "Open the local app to submit audio.")
    if request.headers.get("content-type") != "application/octet-stream":
        raise HTTPException(415, "Expected an audio file.")
    if busy.locked():
        raise HTTPException(409, "Another transcription is running. Try again later.")

    # Serialize model access and keep the temporary file alive through inference.
    async with busy:
        with NamedTemporaryFile() as audio:
            async for chunk in request.stream():
                if audio.tell() + len(chunk) > MAX_BYTES:
                    raise HTTPException(413, "Choose a file up to 100 MiB.")
                audio.write(chunk)
            if not audio.tell():
                raise HTTPException(400, "The audio file is empty.")
            audio.flush()
            try:
                return await asyncio.to_thread(transcribe, audio.name)
            except Exception as exc:
                logging.exception("Transcription failed")
                raise HTTPException(
                    500, "Transcription failed. Check the audio and server log."
                ) from exc


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
