#!/usr/bin/env python3
"""Closing the window must not leave a flying drone without a ground station (#55).

Pure unit tests: no tkinter window, no drone. The GUI object is built without
__init__, and a fake root runs the callbacks that on_closing() schedules.
"""

import os
import sys
import threading
import time
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gui.main_window import DroneControllerGUI  # noqa: E402


class _FakeRoot:
    """Collects after() callbacks, which run_until() then runs like the UI loop."""

    def __init__(self):
        self.pending = []
        self.destroyed = False

    def after(self, _delay_ms, callback, *args):
        self.pending.append((callback, args))

    def destroy(self):
        self.destroyed = True

    def run_until(self, condition, timeout=5):
        deadline = time.time() + timeout
        while not condition() and time.time() < deadline:
            callbacks, self.pending = self.pending, []
            for callback, args in callbacks:
                callback(*args)
            time.sleep(0.005)
        return condition()


class _FakeController:
    def __init__(self, flying=True, lands=True):
        self.is_flying = flying
        self.lands = lands
        self.land_calls = 0
        self.may_finish = threading.Event()
        self.may_finish.set()

    def land(self):
        self.land_calls += 1
        self.may_finish.wait(timeout=5)
        if self.lands:
            self.is_flying = False
        return self.lands


@patch("gui.main_window.messagebox")
class TestCloseWhileFlying(unittest.TestCase):
    def _gui(self, controller):
        gui = object.__new__(DroneControllerGUI)
        gui.controller = controller
        gui.root = _FakeRoot()
        gui.logger = MagicMock()
        gui.log_message = MagicMock()
        gui._closing = False
        # The drone must be on the ground by the time KOMPAS disconnects.
        gui.flying_at_shutdown = []
        gui._app_shutdown = lambda: gui.flying_at_shutdown.append(
            bool(controller and controller.is_flying))
        return gui

    def test_not_flying_quits_without_a_dialog(self, messagebox):
        for controller in (None, _FakeController(flying=False)):
            gui = self._gui(controller)
            gui.on_closing()
            self.assertTrue(gui.root.destroyed)
            self.assertEqual(gui.flying_at_shutdown, [False])
        messagebox.askokcancel.assert_not_called()

    def test_cancel_keeps_the_window_open(self, messagebox):
        messagebox.askokcancel.return_value = False
        controller = _FakeController()
        gui = self._gui(controller)
        gui.on_closing()
        self.assertFalse(gui.root.destroyed)
        self.assertEqual(gui.flying_at_shutdown, [])
        self.assertEqual(controller.land_calls, 0)

        # The next attempt asks again.
        gui.on_closing()
        self.assertEqual(messagebox.askokcancel.call_count, 2)

    def test_land_and_quit_waits_for_the_landing(self, messagebox):
        messagebox.askokcancel.return_value = True
        controller = _FakeController()
        controller.may_finish.clear()
        gui = self._gui(controller)
        gui.on_closing()
        self.assertFalse(gui.root.run_until(lambda: gui.root.destroyed, timeout=0.2))
        self.assertEqual(gui.flying_at_shutdown, [])

        # A second click on the close button changes nothing while landing.
        gui.on_closing()
        self.assertEqual(messagebox.askokcancel.call_count, 1)

        controller.may_finish.set()
        self.assertTrue(gui.root.run_until(lambda: gui.root.destroyed))
        self.assertEqual(gui.flying_at_shutdown, [False])
        self.assertEqual(controller.land_calls, 1)

    def test_landing_seen_only_in_telemetry_is_enough(self, messagebox):
        messagebox.askokcancel.return_value = True
        controller = _FakeController()
        controller.may_finish.clear()   # the reply to "land" never arrives
        gui = self._gui(controller)
        gui.on_closing()
        controller.is_flying = False
        self.assertTrue(gui.root.run_until(lambda: gui.root.destroyed))
        controller.may_finish.set()

    def test_landed_while_the_dialog_was_open(self, messagebox):
        controller = _FakeController()

        def land_meanwhile(*_args, **_kwargs):
            controller.is_flying = False
            return True

        messagebox.askokcancel.side_effect = land_meanwhile
        gui = self._gui(controller)
        gui.on_closing()
        self.assertTrue(gui.root.run_until(lambda: gui.root.destroyed))
        self.assertEqual(controller.land_calls, 0)

    def test_unconfirmed_landing_asks_before_quitting(self, messagebox):
        messagebox.askokcancel.return_value = True
        for quit_anyway in (False, True):
            messagebox.askyesno.reset_mock()
            messagebox.askyesno.return_value = quit_anyway
            gui = self._gui(_FakeController(lands=False))
            gui.on_closing()
            self.assertTrue(gui.root.run_until(lambda: messagebox.askyesno.called))
            self.assertEqual(gui.root.destroyed, quit_anyway)
            self.assertEqual(gui.flying_at_shutdown, [True] if quit_anyway else [])
            self.assertFalse(gui._closing)

    def test_landing_that_never_ends_times_out(self, messagebox):
        messagebox.askokcancel.return_value = True
        messagebox.askyesno.return_value = False
        controller = _FakeController()
        controller.may_finish.clear()
        gui = self._gui(controller)
        with patch.object(DroneControllerGUI, "LAND_ON_CLOSE_TIMEOUT_S", 0.05, create=True):
            gui.on_closing()
            self.assertTrue(gui.root.run_until(lambda: messagebox.askyesno.called))
        self.assertFalse(gui.root.destroyed)
        controller.may_finish.set()


if __name__ == "__main__":
    unittest.main()
