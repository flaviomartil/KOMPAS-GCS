"""Keyboard shortcuts for the flight controls, in one place.

The bindings in the GUI and the hint label under the Telemetry box are both
built from KEY_BINDINGS, so they cannot drift apart. This module imports nothing
from tkinter, so the list can be tested without a display.
"""

# (tkinter keysym, action passed to the GUI, label shown to the user)
KEY_BINDINGS = (
    ('space', 'emergency-stop', 'Space emergency stop'),
    ('w', 'forward', 'W fwd'),
    ('s', 'backward', 'S back'),
    ('a', 'left', 'A left'),
    ('d', 'right', 'D right'),
    ('q', 'rotate-left', 'Q rot L'),
    ('e', 'rotate-right', 'E rot R'),
    ('r', 'up', 'R up'),
    ('f', 'down', 'F down'),
    ('t', 'takeoff', 'T takeoff'),
    ('l', 'land', 'L land'),
)


def shortcut_hint() -> str:
    """The hint shown under the Telemetry box."""
    return 'Keys: ' + ' · '.join(label for _, _, label in KEY_BINDINGS)
