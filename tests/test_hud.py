"""Unit tests for the HUD event helpers.

These avoid starting the HTTP server or opening a browser: they exercise the
pure event-formatting path in ``hud.emit``, ``hud.state`` and ``hud.level``.
"""
import json
import queue
import unittest

import hud


class EmitTests(unittest.TestCase):
    def setUp(self):
        # Keep the module-level client list isolated per test.
        self._original = list(hud._clients)
        hud._clients.clear()

    def tearDown(self):
        hud._clients.clear()
        hud._clients.extend(self._original)

    def _capture(self, emit, *args, **kwargs):
        q = queue.Queue()
        hud._clients.append(q)
        try:
            emit(*args, **kwargs)
            raw = q.get_nowait()
        finally:
            hud._clients.remove(q)
        self.assertTrue(raw.startswith("data: "))
        self.assertTrue(raw.endswith("\n\n"))
        return json.loads(raw[len("data: "):].strip())

    def test_emit_without_clients_is_a_noop(self):
        self.assertIsNone(hud.emit("state", v="idle"))

    def test_emit_includes_type_and_payload(self):
        message = self._capture(hud.emit, "custom", foo="bar", count=2)
        self.assertEqual(message, {"type": "custom", "foo": "bar", "count": 2})

    def test_state_event(self):
        message = self._capture(hud.state, "listening")
        self.assertEqual(message, {"type": "state", "v": "listening"})

    def test_level_rounds_to_three_decimals(self):
        message = self._capture(hud.level, 0.123456)
        self.assertEqual(message, {"type": "level", "v": 0.123})

    def test_level_coerces_numeric_strings(self):
        message = self._capture(hud.level, "0.5")
        self.assertEqual(message, {"type": "level", "v": 0.5})

    def test_emit_fans_out_to_every_client(self):
        first, second = queue.Queue(), queue.Queue()
        hud._clients.extend([first, second])
        try:
            hud.emit("user", text="hello")
            self.assertEqual(json.loads(first.get_nowait()[6:])["text"], "hello")
            self.assertEqual(json.loads(second.get_nowait()[6:])["text"], "hello")
        finally:
            hud._clients.remove(first)
            hud._clients.remove(second)

    def test_event_preserves_unicode(self):
        message = self._capture(hud.emit, "user", text="café")
        self.assertEqual(message["text"], "café")


class PageTests(unittest.TestCase):
    def test_page_is_the_sibling_html_file(self):
        self.assertEqual(hud.PAGE.name, "hud.html")
        self.assertTrue(hud.PAGE.exists())


if __name__ == "__main__":
    unittest.main()
