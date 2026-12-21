import os
import sys
import unittest
from unittest.mock import Mock, patch

if os.getenv("MOCK_MLX") == "1":
    sys.modules["mlx_whisper"] = Mock()

import main


class InterfaceTests(unittest.TestCase):
    def test_interface(self):
        interface = main.build_interface(main.HF_REPO, main.LANGUAGE)
        self.addCleanup(interface.close)
        self.assertEqual(interface.input_components[0].type, "filepath")

    @patch("main.mlx_whisper.transcribe")
    def test_transcription(self, recognize):
        self.assertIsNone(main.transcribe(None, "model", "ja"))
        recognize.assert_not_called()
        recognize.return_value = {"text": "こんにちは"}
        self.assertEqual(main.transcribe("input.wav", "model", "ja"), "こんにちは")
        recognize.assert_called_once_with(
            "input.wav", path_or_hf_repo="model", language="ja"
        )

    def test_error(self):
        with self.assertRaises(main.gr.Error):
            main.for_gradio(int)("invalid")
