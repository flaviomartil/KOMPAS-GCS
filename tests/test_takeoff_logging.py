#!/usr/bin/env python3
"""The flight CSV must start before the takeoff command, so the climb is recorded."""

import os
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from control.drone_controller import DroneController


def make(response):
    calls = []
    connection = Mock()
    connection.send_command = Mock(side_effect=lambda *a, **k: (calls.append('command'), response)[1])
    logger = Mock()
    logger.start_logging = Mock(side_effect=lambda: calls.append('start'))
    logger.stop_logging = Mock(side_effect=lambda: calls.append('stop'))
    controller = DroneController(connection, logger)
    controller.current_battery = 80
    return controller, calls


class TakeoffLoggingTest(unittest.TestCase):
    @patch('control.drone_controller.time.sleep')
    def test_logging_starts_before_the_takeoff_command(self, _sleep):
        controller, calls = make('ok')
        self.assertIs(controller.takeoff(), True)
        self.assertEqual(calls[:2], ['start', 'command'])

    def test_failed_takeoff_closes_the_log_file(self):
        controller, calls = make('error Not in SDK mode')
        self.assertIs(controller.takeoff(), False)
        self.assertEqual(calls.count('start'), 1)
        self.assertEqual(calls.count('stop'), 1)


if __name__ == '__main__':
    unittest.main()
