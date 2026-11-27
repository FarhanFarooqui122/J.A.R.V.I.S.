---
name: Bug report
about: Report something that does not work as documented
title: "[Bug]: "
labels: bug
assignees: ""
---

## What happened

A clear description of the problem.

## Steps to reproduce

1.
2.
3.

Include the exact spoken or typed command, for example:

```text
Hey Jarvis, open Notepad and type hello world
```

## Expected behaviour

What you expected to happen.

## Actual behaviour

What actually happened. Include the console output around the failure and any HUD state (`idle`, `listening`, `thinking`, `speaking`, `error`).

## Environment

- Windows version:
- Python version (`python --version`):
- GPU / VRAM (if any):
- Installed from: `setup.ps1` / manual
- Relevant settings from the top of `jarvis.py` (`WHISPER_MODEL`, `LLM_MODEL`, `ALWAYS_LISTEN`, ...):

## Additional context

Anything else that might help, such as a screenshot of the HUD or whether `--text` reproduces the issue without the microphone.

- [ ] I searched existing issues for duplicates
- [ ] I removed any personal or sensitive information from logs
