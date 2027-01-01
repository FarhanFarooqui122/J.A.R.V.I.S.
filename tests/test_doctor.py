"""Unit tests for the read-only environment doctor helpers."""
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import doctor


class HasModuleTests(unittest.TestCase):
    def test_stdlib_module_is_found(self):
        self.assertTrue(doctor.has_module("json"))

    def test_missing_module_is_not_found(self):
        self.assertFalse(doctor.has_module("jarvis_module_that_does_not_exist"))

    @patch("doctor.importlib.util.find_spec", side_effect=ImportError)
    def test_import_error_is_treated_as_missing(self, find_spec):
        self.assertFalse(doctor.has_module("json"))


class FindEspeakTests(unittest.TestCase):
    @patch("doctor.shutil.which", return_value=r"C:\tools\espeak-ng.exe")
    def test_prefers_the_path_lookup(self, which):
        self.assertEqual(doctor.find_espeak(), r"C:\tools\espeak-ng.exe")

    @patch("doctor.shutil.which", return_value=None)
    def test_falls_back_to_the_default_install_path(self, which):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "espeak-ng.exe"
            exe.write_bytes(b"")
            with patch.object(doctor, "ESPEAK_CANDIDATES", (exe,)):
                self.assertEqual(doctor.find_espeak(), str(exe))

    @patch("doctor.shutil.which", return_value=None)
    def test_returns_none_when_nothing_is_installed(self, which):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.exe"
            with patch.object(doctor, "ESPEAK_CANDIDATES", (missing,)):
                self.assertIsNone(doctor.find_espeak())


class FreeHudPortsTests(unittest.TestCase):
    def test_bound_port_is_excluded(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", 8765))
            except OSError:
                self.skipTest("port 8765 is already in use")
            free = doctor.free_hud_ports()
            self.assertNotIn(8765, free)

    def test_returns_only_ports_in_the_hud_range(self):
        for port in doctor.free_hud_ports():
            self.assertIn(port, doctor.HUD_PORTS)


class CheckFilesTests(unittest.TestCase):
    def test_directory_named_hud_html_is_reported_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "hud.html"
            page.mkdir()
            before = doctor.failures
            try:
                with patch.object(doctor, "HUD_PAGE", page), patch("builtins.print") as printed:
                    doctor.check_files()
                self.assertEqual(doctor.failures, before + 1)
                printed.assert_any_call("  [FAIL] hud.html is missing next to doctor.py")
            finally:
                doctor.failures = before


if __name__ == "__main__":
    unittest.main()
