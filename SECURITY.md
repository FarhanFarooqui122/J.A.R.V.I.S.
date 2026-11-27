# Security Policy

J.A.R.V.I.S runs locally on Windows and can control the mouse, keyboard, windows and system power. This document describes the security model and how to report a problem.

## Supported versions

Security fixes are applied to the latest commit on `main`. There are no long-term support branches.

## Reporting a vulnerability

Please **do not** open a public issue for a security problem. Use GitHub's private reporting flow:

1. Open the repository's **Security** tab.
2. Choose **Report a vulnerability** to start a private security advisory.
3. Include the affected file or action, reproduction steps, and the expected vs. actual behaviour.

Please avoid attaching secrets, API keys or personal audio recordings. You can expect an acknowledgement and a coordinated disclosure once the issue is confirmed.

## Security model

- **Fixed action whitelist.** The language model can only emit JSON actions that are keys in the `ACTIONS` dictionary (`jarvis.py`). There is deliberately no "run any shell command" action.
- **Protected windows.** `close_window` refuses to close titles matching `PROTECTED_TITLES` (PowerShell, Command Prompt, Windows Terminal, VS Code, Jarvis).
- **Explicit elevation.** `open_command_prompt_admin` goes through the normal Windows UAC prompt, so elevation is always visible to the user.
- **Panic switch.** `pyautogui.FAILSAFE` is enabled: moving the mouse into a screen corner aborts automated input.
- **Local-only processing.** Wake word, speech-to-text, the language model and text-to-speech run on the machine. Audio and transcripts are not uploaded to a cloud API.
- **Loopback HUD.** `hud.py` binds `127.0.0.1` on a local port and serves the HUD only to the local machine.

## Local data

- Model weights are downloaded and cached by Hugging Face on first run.
- Console logs may contain spoken commands; they stay on the machine.
- The HUD records nothing and exposes only in-memory state to `127.0.0.1`.

## Hardening recommendations

- Run J.A.R.V.I.S as a **standard user**, not as Administrator.
- Install [espeak-ng](https://github.com/espeak-ng/espeak-ng/releases) from the official release page only.
- Review every new action before merging it; a new action must not bypass the whitelist or silently execute shell commands.
- Keep Python dependencies (`transformers`, `faster-whisper`, `pyautogui`, ...) up to date.
- Do not expose the HUD port to your network; the server is intentionally loopback-only.

## Scope

In scope: bypassing the action whitelist, closing protected windows, unintended command execution, local data leakage, and HUD endpoints reachable beyond loopback.

Out of scope: actions the user explicitly asks J.A.R.V.I.S to perform, vulnerabilities in third-party model weights, and operating-system behaviour outside the assistant's control.
