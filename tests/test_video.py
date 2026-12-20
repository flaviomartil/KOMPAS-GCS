#!/usr/bin/env python3
"""
Video System Test for KOMPAS ground control station
Tests video streaming, HUD overlay, and recording functionality
"""

import sys
import os
import cv2
import numpy as np

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_video_modules_import():
    """The video modules import."""
    from communication.video_stream import HUDOverlay, VideoStream
    from gui.video_window import VideoWindow
    from utils.video_recorder import TelemetryVideoAnalyzer, VideoRecorder

    assert all([HUDOverlay, VideoStream, VideoWindow, TelemetryVideoAnalyzer, VideoRecorder])


def test_hud_overlay_keeps_the_frame_shape():
    """The HUD draws on a frame and returns one of the same size."""
    from communication.video_stream import HUDOverlay

    test_frame = np.zeros((720, 960, 3), dtype=np.uint8)
    test_telemetry = {
        'battery': 75,
        'altitude': 150,
        'speed_total': 25.5,
        'pitch': 5,
        'roll': -2,
        'yaw': 180,
        'temperature': 35
    }
    test_flight_status = {
        'is_flying': True,
        'mode': 'manual',
        'flight_time': 120
    }

    hud_frame = HUDOverlay().apply_hud(test_frame, test_telemetry, test_flight_status)

    assert hud_frame is not None
    assert hud_frame.shape == test_frame.shape
    assert hud_frame.any(), "the HUD drew nothing on a black frame"


def test_video_recorder_starts_idle(tmp_path):
    """A new recorder is not recording."""
    from utils.video_recorder import VideoRecorder

    recorder = VideoRecorder(str(tmp_path / "recordings"))

    assert not recorder.get_recording_stats()['is_recording']


def test_video_stream_starts_idle():
    """A new stream object is not streaming (it never connects here)."""
    from communication.video_stream import VideoStream

    video_stream = VideoStream("127.0.0.1", 11111)  # Mock IP

    assert not video_stream.get_stream_stats()['is_streaming']


def test_opencv_basic_operations():
    """OpenCV can convert, resize and draw on a frame."""
    frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(frame, (320, 240))
    cv2.putText(frame, "TEST", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    assert gray.shape == (480, 640)
    assert resized.shape == (240, 320, 3)


def create_test_video():
    """Create a test video file for demonstration"""
    try:
        print("\nCreating test video demonstration...")
        
        # Create test video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter('test_video_demo.mp4', fourcc, 20.0, (640, 480))
        
        # Create frames with moving elements
        for i in range(100):  # 5 seconds at 20 FPS
            # Create frame
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            
            # Add moving circle (simulated drone movement)
            center_x = int(320 + 100 * np.sin(i * 0.1))
            center_y = int(240 + 50 * np.cos(i * 0.1))
            cv2.circle(frame, (center_x, center_y), 20, (0, 255, 0), -1)
            
            # Add simulated HUD elements
            cv2.putText(frame, f"BAT: {100 - i//2}%", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"ALT: {50 + i}cm", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"SPD: {i % 50}cm/s", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Add crosshair
            cv2.line(frame, (320-20, 240), (320+20, 240), (0, 255, 0), 2)
            cv2.line(frame, (320, 240-20), (320, 240+20), (0, 255, 0), 2)
            
            # Add frame counter
            cv2.putText(frame, f"Frame: {i}", (500, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            out.write(frame)
        
        out.release()
        print("✓ Test video created: test_video_demo.mp4")
        
    except Exception as e:
        print(f"✗ Error creating test video: {e}")


if __name__ == "__main__":
    # Run the video system tests; pass --create-demo to also write a demo video
    import pytest

    result = pytest.main([__file__, "-v"])

    if result == 0 and len(sys.argv) > 1 and sys.argv[1] == "--create-demo":
        create_test_video()

    sys.exit(int(result))
