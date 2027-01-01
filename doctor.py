#!/usr/bin/env python3
"""Read-only environment check for J.A.R.V.I.S.

Usage:
    python doctor.py

Reports Python, core packages, espeak-ng, CUDA/GPU memory and HUD port
availability without loading any model. Exits 1 when something required is
missing, otherwise 0.
"""
from __future__ import annotations

import importlib.util
import shutil
import socket
import sys
from pathlib import Path

MIN_PYTHON = (3, 12)
ROOT = Path(__file__).resolve().parent
HUD_PAGE = ROOT / "hud.html"
HUD_PORTS = range(8765, 8776)
ESPEAK_CANDIDATES = (
    Path(r"C:\Program Files\eSpeak NG\espeak-ng.exe"),
    Path(r"C:\Program Files (x86)\eSpeak NG\espeak-ng.exe"),
)

CORE_PACKAGES = [
    ("torch", "torch"),
    ("transformers", "transformers"),
    ("accelerate", "accelerate"),
    ("faster-whisper", "faster_whisper"),
    ("openwakeword", "openwakeword"),
    ("kokoro", "kokoro"),
    ("soundfile", "soundfile"),
    ("sounddevice", "sounddevice"),
    ("pyautogui", "pyautogui"),
    ("pygetwindow", "pygetwindow"),
    ("numpy", "numpy"),
]

RECOMMENDED_PACKAGES = [
    ("bitsandbytes", "bitsandbytes"),
    ("pyttsx3", "pyttsx3"),
    ("psutil", "psutil"),
    ("PySide6", "PySide6"),
]

failures = 0
warnings = 0


def ok(message: str) -> None:
    print(f"  [ OK ] {message}")


def warn(message: str) -> None:
    global warnings
    warnings += 1
    print(f"  [WARN] {message}")


def fail(message: str) -> None:
    global failures
    failures += 1
    print(f"  [FAIL] {message}")


def has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def free_hud_ports() -> list[int]:
    free = []
    for port in HUD_PORTS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                continue
            free.append(port)
    return free


def find_espeak() -> str | None:
    for name in ("espeak-ng", "espeak-ng.exe", "espeak"):
        path = shutil.which(name)
        if path:
            return path
    # The Windows installer does not always add espeak-ng to PATH.
    for candidate in ESPEAK_CANDIDATES:
        if candidate.is_file():
            return str(candidate)
    return None


def check_python() -> None:
    version = ".".join(str(part) for part in sys.version_info[:3])
    if sys.version_info[:2] >= MIN_PYTHON:
        ok(f"Python {version}")
    else:
        fail(f"Python {version} is too old (need {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+)")


def check_packages() -> None:
    print("\nCore packages")
    for label, module in CORE_PACKAGES:
        if has_module(module):
            ok(label)
        else:
            fail(f"{label} is not installed")

    print("\nRecommended packages")
    for label, module in RECOMMENDED_PACKAGES:
        if has_module(module):
            ok(label)
        else:
            warn(f"{label} is not installed (optional)")


def check_espeak() -> None:
    print("\nSpeech")
    path = find_espeak()
    if path:
        ok(f"espeak-ng: {path}")
    else:
        warn("espeak-ng not found; Kokoro needs it (https://github.com/espeak-ng/espeak-ng/releases)")


def check_gpu() -> None:
    print("\nGPU")
    if not has_module("torch"):
        warn("torch is missing, so the GPU cannot be checked")
        return
    try:
        import torch
    except Exception as exc:  # pragma: no cover - depends on the machine
        warn(f"torch failed to import: {exc}")
        return

    ok(f"torch {torch.__version__}")
    if not torch.cuda.is_available():
        warn("CUDA is not available; the smaller fallback model will run on CPU")
        return

    try:
        name = torch.cuda.get_device_name(0)
        memory = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
        ok(f"CUDA device: {name} ({memory:.1f} GB)")
    except Exception as exc:  # pragma: no cover - driver-specific
        warn(f"CUDA is available but the device could not be queried: {exc}")


def check_files() -> None:
    print("\nFiles")
    if HUD_PAGE.is_file():
        ok(f"{HUD_PAGE.name} is present")
    else:
        fail(f"{HUD_PAGE.name} is missing next to doctor.py")


def check_hud_ports() -> None:
    print("\nHUD ports")
    free = free_hud_ports()
    if not free:
        warn("no free port in 8765-8775; stop the process using them or run with --no-hud")
    else:
        ok(f"{len(free)} free port(s); first is {free[0]}")


def main() -> int:
    print("J.A.R.V.I.S environment check")
    print("=" * 32)

    check_python()
    check_files()
    check_packages()
    check_espeak()
    check_gpu()
    check_hud_ports()

    print("\nSummary")
    if failures:
        print(f"  {failures} required item(s) missing, {warnings} warning(s)")
        return 1
    if warnings:
        print(f"  Ready, with {warnings} warning(s)")
    else:
        print("  Ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
