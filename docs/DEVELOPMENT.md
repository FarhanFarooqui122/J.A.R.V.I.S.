# Development

This page is for working on J.A.R.V.I.S itself. For the user-facing setup, see the
[README](../README.md#setup).

## Environment

- Windows 10/11, Python 3.12 (`.python-version`).
- An NVIDIA GPU is recommended but not required; the code falls back to a smaller model and CPU.
- `espeak-ng` is needed for Kokoro speech.

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

The script creates `.venv`, installs the CUDA 12.6 PyTorch wheel and the runtime requirements.
Install the dev tools separately:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

## Running

```powershell
.\run.ps1            # voice mode
.\run.ps1 --text     # typed commands; skips the microphone pipeline
.\run.ps1 --no-hud   # no HUD window
```

`--text` is the fastest way to iterate: it bypasses the wake word, calibration, recording and
transcription stages and feeds typed lines directly into planning and dispatch.

## Checks

Run the full suite before committing:

```powershell
.\check.ps1
```

It compiles the entry points, runs `ruff check .` and the unit tests — the same checks as CI
(`.github/workflows/ci.yml`). To run them individually:

```powershell
python -m py_compile jarvis.py hud.py doctor.py
python -m ruff check .
python -m unittest discover -s tests -v
```

Ruff's conservative rule set lives in `pyproject.toml`. The optional `.pre-commit-config.yaml` runs
the same lint and test hooks; install `pre-commit` separately and enable it with
`pre-commit install`.

## Environment doctor

`doctor.py` inspects the machine without loading a model:

```powershell
python doctor.py
```

It reports Python, core and recommended packages, `espeak-ng`, CUDA and GPU memory, and the first
free HUD port. It exits non-zero when a required item is missing and zero with warnings when only
optional pieces (such as `psutil` or CUDA) are absent.

## Repository layout

| Path | Responsibility |
| --- | --- |
| `jarvis.py` | Entry point: settings, models, wake word, recording, planning, `ACTIONS`, speech. |
| `hud.py` | Loopback HTTP server, SSE event stream, window lifecycle. |
| `hud.html` | HUD front-end; no build step. |
| `docs/` | Deep-dive documentation. |
| `setup.ps1` / `run.ps1` | Windows setup and launch helpers. |
| `check.ps1` | One-command local checks: compile, lint and unit tests. |
| `.pre-commit-config.yaml` | Optional git hooks for ruff and the unit tests. |
| `requirements.txt` | Runtime dependencies (PyTorch installed separately). |
| `requirements-dev.txt` | `ruff` only. |

## Where things live in `jarvis.py`

| Area | Rough location |
| --- | --- |
| Settings and `APPS` | top of the file (`APPS` around line 180) |
| `WINDOW_ALIASES`, `PROTECTED_TITLES` | around line 277 |
| Scroll presets | around line 347 |
| Action handlers | before `ACTIONS` |
| `ACTIONS` whitelist | around line 835 |
| `SYSTEM` prompt | around line 892 |
| `run_command()` dispatch | around line 1107 |

Line numbers drift; search for the constant names instead.

## Common tasks

| Task | Guide |
| --- | --- |
| Add a capability | [Adding an action](ADDING-ACTIONS.md) |
| Change a setting | [Configuration](CONFIGURATION.md) |
| Understand the audio flow | [Voice pipeline](VOICE-PIPELINE.md) |
| Work on the interface | [HUD](HUD.md) |
| Fix a common problem | [FAQ](FAQ.md) |

## Debugging tips

- Keep the console visible: the transcript, the parsed action JSON and action errors are printed
  there.
- A parse error means Qwen did not return valid JSON; retry the command before changing code.
- `Unknown action:` means the model named something that is not in `ACTIONS`; check the `SYSTEM`
  prompt lists the action exactly.
- If the HUD is not updating, open the printed URL manually and check `/events` in the browser
  developer tools.
- The microphone is intentionally stopped while Jarvis speaks to prevent feedback.

## Commit style

Use a short conventional prefix: `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`. Keep unrelated
changes in separate commits. See [CONTRIBUTING.md](../CONTRIBUTING.md) for the pull-request
checklist.
