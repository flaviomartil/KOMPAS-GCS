#!/usr/bin/env python3
"""The logging settings in the config file must reach logging."""

import importlib.util
import logging
import os
import unittest

# Load utils/logger.py on its own: the utils package __init__ pulls in cv2 and the
# other runtime dependencies, which this unit does not need.
_HERE = os.path.dirname(os.path.abspath(__file__))
_LOGGER = os.path.join(os.path.dirname(_HERE), 'src', 'utils', 'logger.py')
_spec = importlib.util.spec_from_file_location('kompas_logger', _LOGGER)
_logger = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_logger)
level_from_config = _logger.level_from_config


class LoggingConfigTest(unittest.TestCase):
    def test_level_follows_the_logging_section(self):
        self.assertEqual(level_from_config({'logging': {'level': 'DEBUG'}}), logging.DEBUG)
        self.assertEqual(level_from_config({'logging': {'level': 'WARNING'}}), logging.WARNING)
        self.assertEqual(level_from_config({'logging': {'level': 'CRITICAL'}}), logging.CRITICAL)

    def test_unknown_level_falls_back_to_info(self):
        self.assertEqual(level_from_config({'logging': {'level': 'LOUD'}}), logging.INFO)
        self.assertEqual(level_from_config({}), logging.INFO)

    def test_debug_mode_wins_over_the_logging_level(self):
        config = {'logging': {'level': 'ERROR'}, 'advanced': {'enable_debug_mode': True}}
        self.assertEqual(level_from_config(config), logging.DEBUG)


if __name__ == '__main__':
    unittest.main()
