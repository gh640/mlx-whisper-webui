# `mlx-whisper` Web UI

Fast STT (Speach-to-Text) Web UI with mlx-whisper. The model is Whisper Large-3-Turbo.

## Prerequisites

- Apple Silicon Mac
- Python `>=3.12`
- uv `>=0.4.0`

## Security notice

The current Gradio dependency installs a vulnerable version of `orjson`. Until [issue #3](https://github.com/gh640/mlx-whisper-webui/issues/3) is resolved, avoid untrusted inputs, LAN or internet exposure, tunnels and reverse proxies. Stop the app when not needed. The app explicitly binds to loopback and disables Gradio sharing; this reduces exposure but does not fix the vulnerability. See [the upstream disclosure](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/).

## Usage

Install the packages.

```bash
uv sync
```

Run the app.

```bash
uv run main.py
```

Open http://127.0.0.1:7860 with your browser and you can view the app.

![screenshot](./assets/screenshot-1.png)

## Reference

- [mlx-whisper · PyPI](https://pypi.org/project/mlx-whisper/)
- [gradio · PyPI](https://pypi.org/project/gradio/)
- [openai/whisper: Robust Speech Recognition via Large-Scale Weak Supervision](https://github.com/openai/whisper)
