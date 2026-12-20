"""The GUI hint and the real bindings must come from the same list (issue #8)."""

import importlib.util
import os
import unittest

# Load the module by path: src/utils/__init__.py imports cv2 and the GUI stack.
_HERE = os.path.dirname(os.path.abspath(__file__))
_PATH = os.path.join(os.path.dirname(_HERE), 'src', 'utils', 'keyboard.py')
_spec = importlib.util.spec_from_file_location('kompas_keyboard', _PATH)
_keyboard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_keyboard)
KEY_BINDINGS = _keyboard.KEY_BINDINGS
shortcut_hint = _keyboard.shortcut_hint


class KeyboardTest(unittest.TestCase):
    def test_every_binding_has_a_key_an_action_and_a_label(self):
        for keysym, action, label in KEY_BINDINGS:
            self.assertTrue(keysym and action and label, (keysym, action, label))

    def test_the_hint_names_every_key(self):
        hint = shortcut_hint()
        for keysym, _, _ in KEY_BINDINGS:
            self.assertIn(keysym.upper() if keysym != 'space' else 'Space', hint)

    def test_keys_are_unique(self):
        keys = [keysym for keysym, _, _ in KEY_BINDINGS]
        self.assertEqual(len(keys), len(set(keys)))

    def test_emergency_stop_is_first_in_the_hint(self):
        self.assertEqual(KEY_BINDINGS[0][1], 'emergency-stop')
        self.assertTrue(shortcut_hint().startswith('Keys: Space emergency stop'))


if __name__ == '__main__':
    unittest.main()
