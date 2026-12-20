"""Unit tests for video recording configuration handling (issue #28)."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from utils.video_recorder import VideoRecorder


class VideoRecorderConfigTests(unittest.TestCase):
    def test_defaults_when_no_config_given(self):
        with tempfile.TemporaryDirectory() as tmp:
            recorder = VideoRecorder(output_dir=tmp)
            self.assertEqual(recorder.output_dir, Path(tmp))
            self.assertEqual(recorder.fps, 30.0)
            self.assertEqual(recorder.codec_name, "mp4v")

    def test_settings_from_video_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            rec_dir = Path(tmp) / "nested" / "clips"
            recorder = VideoRecorder(video_config={
                "recording_directory": str(rec_dir),
                "video_codec": "XVID",
                "frame_rate": 24,
            })
            self.assertTrue(rec_dir.is_dir())
            self.assertEqual(recorder.output_dir, rec_dir)
            self.assertEqual(recorder.fps, 24.0)
            self.assertEqual(recorder.codec_name, "XVID")

    def test_start_recording_writes_to_configured_directory_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            rec_dir = Path(tmp) / "out"
            fake_writer = MagicMock()
            fake_writer.isOpened.return_value = True
            with patch("utils.video_recorder.cv2.VideoWriter_fourcc", return_value=12345) as fourcc_fn:
                recorder = VideoRecorder(video_config={
                    "recording_directory": str(rec_dir),
                    "video_codec": "XVID",
                    "frame_rate": 15,
                })
            fourcc_fn.assert_called_once_with(*"XVID")

            with patch("utils.video_recorder.cv2.VideoWriter", return_value=fake_writer) as writer_cls:
                ok = recorder.start_recording("clip.mp4")

            self.assertTrue(ok)
            expected_path = str(rec_dir / "clip.mp4")
            writer_cls.assert_called_once_with(expected_path, 12345, 15.0, (960, 720))

            metadata_path = Path(expected_path.replace(".mp4", "_metadata.json"))
            self.assertTrue(metadata_path.exists())
            data = json.loads(metadata_path.read_text())
            self.assertEqual(data["recording_info"]["fps"], 15.0)
            self.assertEqual(data["recording_info"]["codec"], "XVID")
            recorder.stop_recording()


if __name__ == "__main__":
    unittest.main()
