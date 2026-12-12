import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

import main

ORIGIN = "http://127.0.0.1:7860"


class WebUITest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(
            main.app,
            base_url=ORIGIN,
            headers={"Origin": ORIGIN, "Content-Type": "application/octet-stream"},
        )
        self.addCleanup(self.client.close)

    def test_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("MediaRecorder", response.text)

    def test_transcription(self):
        def infer(path, *, path_or_hf_repo, language):
            self.assertEqual(Path(path).read_bytes(), b"audio")
            self.assertEqual(path_or_hf_repo, "mlx-community/whisper-turbo")
            self.assertEqual(language, "ja")
            return {"text": "こんにちは"}

        whisper = Mock()
        whisper.transcribe.side_effect = infer
        with patch.dict(sys.modules, mlx_whisper=whisper):
            response = self.client.post("/transcribe", content=b"audio")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.text, "こんにちは")
        self.assertFalse(Path(whisper.transcribe.call_args.args[0]).exists())

    def test_rejected_uploads(self):
        post = self.client.post
        self.assertEqual(post("/transcribe", content=b"").status_code, 400)
        with patch.object(main, "MAX_BYTES", 2):
            self.assertEqual(post("/transcribe", content=b"abc").status_code, 413)
        for header, status in [
            ({"Origin": "https://example.org"}, 403),
            ({"Host": "example.org"}, 400),
            ({"Content-Type": "text/plain"}, 415),
        ]:
            response = post("/transcribe", content=b"audio", headers=header)
            self.assertEqual(response.status_code, status)

    def test_failure(self):
        with patch.object(
            main, "transcribe", side_effect=RuntimeError("private")
        ) as infer:
            with self.assertLogs(level="ERROR"):
                response = self.client.post("/transcribe", content=b"audio")
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private", response.text)
        self.assertFalse(Path(infer.call_args.args[0]).exists())
        self.assertFalse(main.busy.locked())
