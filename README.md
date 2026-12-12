# MLX Whisper Web UI

Transcribe Japanese audio locally with mlx-community/whisper-turbo.

## Prerequisites

- Apple Silicon Mac
- Python 3.12 (the version pinned in this repository)
- uv and FFmpeg on PATH

## Usage

Stop any older instance first. From the project directory, run

```bash
uv sync --locked
uv run --locked main.py
```

Open http://127.0.0.1:7860 in your browser. Choose a trusted audio file or
use **Record** and **Stop recording**, preview the audio, then select
**Transcribe**. The model downloads from Hugging Face on first use.
The app accepts one recording at a time, up to 100 MiB. Use **Clear** to
reset the page. Stop the server with Ctrl+C.

## Local use and upgrades

The server binds to 127.0.0.1 and accepts uploads from the local page only.
Do not expose it through tunnels or reverse proxies. Audio is written to a
temporary file during transcription and removed when processing finishes.

For [issue #3](https://github.com/gh640/mlx-whisper-webui/issues/3), the
Gradio UI was replaced with FastAPI and a browser page to remove the
transitive orjson dependency. The old Gradio API and sharing links are
no longer available. After syncing, verify that the following command
prints no dependency tree before resuming use with trusted audio.

```bash
uv tree --frozen --invert --package orjson
```

Keep the server local even after upgrading. Recheck the dependency tree and
[upstream security updates](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/)
before reintroducing Gradio or orjson.

## Tests

```bash
uv run --locked --with httpx==0.28.1 python -m unittest -v
```

The Python tests mock MLX. To check recording and recovery with simulated
browser events, run `node --test recording.test.mjs` with Node.js 22 or later.
Node.js is only needed for this test.

On an Apple Silicon Mac, also transcribe a short Japanese
clip and a microphone recording, then try an invalid audio file and confirm
that an error appears and another valid clip can be submitted.
