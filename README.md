# `mlx-whisper` Web UI

Fast STT (Speach-to-Text) Web UI with mlx-whisper. The model is Whisper Large-3-Turbo.

## Prerequisites

- Apple Silicon Mac running macOS 14 (Sonoma) or later
- Python `>=3.12`
- uv `>=0.4.0`

## Usage

Install the packages.

```bash
uv sync --locked
```

Run the app.

```bash
uv run main.py
```

Open http://127.0.0.1:7860 with your browser and you can view the app.

![screenshot](./assets/screenshot-1.png)

Keep the app on localhost and use trusted audio files. Check that
`GRADIO_SERVER_NAME` and `GRADIO_SHARE` are unset before starting it.
After upgrading from Gradio 5, sync the environment and restart the app
to pick up the updated dependencies.

## Reference

- [mlx-whisper · PyPI](https://pypi.org/project/mlx-whisper/)
- [gradio · PyPI](https://pypi.org/project/gradio/)
- [openai/whisper: Robust Speech Recognition via Large-Scale Weak Supervision](https://github.com/openai/whisper)
