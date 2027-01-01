"""Unit tests for the HUD event helpers.

These avoid starting the HTTP server or opening a browser: they exercise the
pure event-formatting path in ``hud.emit``, ``hud.state`` and ``hud.level``.
"""
import json
import queue
import unittest
from unittest.mock import Mock, patch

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

    def test_emit_delivers_to_a_snapshot_of_clients(self):
        first, second = queue.Queue(), queue.Queue()
        original_put = first.put

        def disconnect_second_and_put(message, *args, **kwargs):
            # Simulate a stream closing while the event is being fanned out.
            if second in hud._clients:
                hud._clients.remove(second)
            original_put(message, *args, **kwargs)

        first.put = disconnect_second_and_put
        hud._clients.extend([first, second])
        try:
            hud.emit("user", text="hello")
            self.assertEqual(json.loads(second.get_nowait()[6:])["text"], "hello")
            self.assertNotIn(second, hud._clients)
        finally:
            for client in (first, second):
                if client in hud._clients:
                    hud._clients.remove(client)


class StatsTests(unittest.TestCase):
    @patch("hud.psutil", None)
    def test_without_psutil_returns_no_stats(self):
        self.assertEqual(hud._stats(), {})

    @patch("hud.psutil")
    def test_reports_cpu_ram_and_battery_when_available(self, psutil):
        psutil.cpu_percent.return_value = 12.5
        psutil.virtual_memory.return_value.percent = 34.0
        psutil.sensors_battery.return_value.percent = 56.0
        self.assertEqual(hud._stats(), {"cpu": 12.5, "ram": 34.0, "bat": 56.0})

    @patch("hud.psutil")
    def test_battery_failure_keeps_cpu_and_ram(self, psutil):
        psutil.cpu_percent.return_value = 12.5
        psutil.virtual_memory.return_value.percent = 34.0
        psutil.sensors_battery.side_effect = OSError("no battery")
        self.assertEqual(hud._stats(), {"cpu": 12.5, "ram": 34.0})

    @patch("hud.psutil")
    def test_memory_failure_keeps_cpu(self, psutil):
        psutil.cpu_percent.return_value = 12.5
        psutil.virtual_memory.side_effect = RuntimeError("no memory")
        psutil.sensors_battery.return_value = None
        self.assertEqual(hud._stats(), {"cpu": 12.5})

    @patch("hud.psutil")
    def test_omits_battery_when_the_machine_has_none(self, psutil):
        psutil.cpu_percent.return_value = 12.5
        psutil.virtual_memory.return_value.percent = 34.0
        psutil.sensors_battery.return_value = None
        self.assertEqual(hud._stats(), {"cpu": 12.5, "ram": 34.0})


class WindowTests(unittest.TestCase):
    """Exercise the window launcher without opening Edge or starting a server."""

    def setUp(self):
        self._saved = (hud._hud_proc, hud._hud_visible, hud._hud_port)
        hud._hud_proc = None
        hud._hud_visible = False
        hud._hud_port = 8765

    def tearDown(self):
        hud._hud_proc, hud._hud_visible, hud._hud_port = self._saved

    @patch("hud.subprocess.Popen")
    def test_show_hud_requests_fullscreen_by_default(self, popen):
        hud._show_hud()
        command = popen.call_args.args[0]
        self.assertIn("--start-fullscreen", command)
        self.assertTrue(hud._hud_visible)

    @patch("hud.subprocess.Popen")
    def test_show_hud_can_open_a_windowed_app(self, popen):
        hud._show_hud(fullscreen=False)
        command = popen.call_args.args[0]
        self.assertNotIn("--start-fullscreen", command)
        self.assertIn("http://127.0.0.1:8765", command)

    @patch("hud.subprocess.Popen")
    def test_show_hud_is_idempotent_while_visible(self, popen):
        hud._show_hud()
        hud._show_hud()
        self.assertEqual(popen.call_count, 1)

    @patch("hud.webbrowser.open")
    @patch("hud.subprocess.Popen", side_effect=OSError("no edge"))
    def test_show_hud_falls_back_to_the_default_browser(self, popen, browser_open):
        hud._show_hud()
        browser_open.assert_called_once_with("http://127.0.0.1:8765")
        self.assertTrue(hud._hud_visible)

    @patch("hud.subprocess.Popen")
    def test_hide_hud_terminates_the_window_process(self, popen):
        proc = Mock()
        hud._hud_proc = proc
        hud._hud_visible = True
        hud._hide_hud()
        proc.terminate.assert_called_once_with()
        self.assertIsNone(hud._hud_proc)
        self.assertFalse(hud._hud_visible)

    def test_hide_hud_is_a_noop_when_not_visible(self):
        proc = Mock()
        hud._hud_proc = proc
        hud._hide_hud()
        proc.terminate.assert_not_called()


class ServerTests(unittest.TestCase):
    """Exercise server shutdown without binding a real port."""

    def setUp(self):
        self._original = (hud._hud_srv, hud._hud_port)
        hud._hud_srv = None
        hud._hud_port = None

    def tearDown(self):
        hud._hud_srv, hud._hud_port = self._original

    @patch("hud._show_hud")
    @patch("hud.ThreadingHTTPServer")
    def test_start_reuses_an_active_server(self, server_cls, show_hud):
        srv = Mock()
        hud._hud_srv = srv
        hud._hud_port = 8766
        self.assertEqual(hud.start(fullscreen=False), (srv, 8766))
        server_cls.assert_not_called()
        show_hud.assert_called_once_with(False)

    @patch("hud._hide_hud")
    def test_stop_shuts_down_and_closes_the_server_socket(self, hide_hud):
        srv = Mock()
        hud._hud_srv = srv
        hud.stop()
        hide_hud.assert_called_once_with()
        srv.shutdown.assert_called_once_with()
        srv.server_close.assert_called_once_with()
        self.assertIsNone(hud._hud_srv)

    @patch("hud._hide_hud")
    def test_stop_still_closes_the_socket_when_shutdown_fails(self, hide_hud):
        srv = Mock()
        srv.shutdown.side_effect = RuntimeError("not serving")
        hud._hud_srv = srv
        hud.stop()
        srv.server_close.assert_called_once_with()
        self.assertIsNone(hud._hud_srv)


if __name__ == "__main__":
    unittest.main()
