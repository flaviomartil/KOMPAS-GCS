"""Unit tests for HUD configuration handling (issue #27)."""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from communication.video_stream import HUDOverlay
from gui.video_window import VideoWindow


class HUDOverlayConfigTests(unittest.TestCase):
    def test_defaults_when_no_config_given(self):
        hud = HUDOverlay()
        self.assertTrue(hud.hud_enabled)
        self.assertTrue(hud.show_crosshair)
        self.assertTrue(hud.show_telemetry)
        self.assertTrue(hud.show_horizon)
        self.assertTrue(hud.show_compass)
        self.assertEqual(hud.font_scale, 0.6)
        self.assertEqual(hud.text_color, (0, 255, 0))
        self.assertEqual(hud.warning_color, (0, 0, 255))

    def test_show_flags_and_font_scale_from_config(self):
        hud = HUDOverlay({
            "enable_hud": False,
            "show_crosshair": False,
            "show_telemetry": False,
            "show_artificial_horizon": False,
            "show_compass": False,
            "font_scale": 1.2,
        })
        self.assertFalse(hud.hud_enabled)
        self.assertFalse(hud.show_crosshair)
        self.assertFalse(hud.show_telemetry)
        self.assertFalse(hud.show_horizon)
        self.assertFalse(hud.show_compass)
        self.assertEqual(hud.font_scale, 1.2)

    def test_rgb_colors_converted_to_bgr(self):
        hud = HUDOverlay({
            "hud_color_r": 255,
            "hud_color_g": 0,
            "hud_color_b": 0,
            "warning_color_r": 255,
            "warning_color_g": 128,
            "warning_color_b": 10,
        })
        self.assertEqual(hud.text_color, (0, 0, 255))
        self.assertEqual(hud.warning_color, (10, 128, 255))

    def test_enable_hud_false_skips_drawing_until_toggled(self):
        hud = HUDOverlay({"enable_hud": False})
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        out = hud.apply_hud(frame, {"battery": 80}, {})
        self.assertTrue(np.array_equal(out, frame))

        hud.toggle_hud()
        self.assertTrue(hud.hud_enabled)
        out_after = hud.apply_hud(frame, {"battery": 80}, {})
        self.assertFalse(np.array_equal(out_after, frame))

    def test_video_window_passes_hud_config(self):
        win = VideoWindow(parent=None, config={
            "hud": {
                "show_crosshair": False,
                "hud_color_r": 255,
                "hud_color_g": 0,
                "hud_color_b": 0,
            }
        })
        self.assertFalse(win.hud_overlay.show_crosshair)
        self.assertEqual(win.hud_overlay.text_color, (0, 0, 255))
    
    def test_default_config_warnings_are_red(self):
        # The shipped defaults must give red warnings (BGR (0, 0, 255)).
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        from config.settings import DEFAULT_CONFIG, load_config
        self.assertEqual(HUDOverlay(DEFAULT_CONFIG["hud"]).warning_color, (0, 0, 255))
        cfg_path = os.path.join(os.path.dirname(__file__), "..", "config", "drone_config.yaml")
        self.assertEqual(HUDOverlay(load_config(cfg_path)["hud"]).warning_color, (0, 0, 255))

if __name__ == "__main__":
    unittest.main()
