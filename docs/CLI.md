# Command line

J.A.R.V.I.S is launched through `jarvis.py` or the `run.ps1` wrapper. There are only two flags, and
both are optional.

## Usage

```powershell
python jarvis.py [--text] [--no-hud]
```

Or through the wrapper, which forwards every argument:

```powershell
.\run.ps1 [--text] [--no-hud]
```

## Flags

| Flag | Effect |
| --- | --- |
| `--text` | Type commands instead of using the microphone. Skips wake word, calibration, recording and transcription. `exit` or `quit` ends the session. |
| `--no-hud` | Do not start the HUD server or open the HUD window. |

There is no `--help` shortcut worth using: models are loaded at import time, before argument
parsing, so the interpreter starts the pipeline first.

## Examples

```powershell
# Normal voice mode with the HUD
.\run.ps1

# Debug the planner and actions without a microphone
.\run.ps1 --text

# Voice mode without the Stark interface
.\run.ps1 --no-hud

# Both flags
.\run.ps1 --text --no-hud
```

Typical `--text` session:

```text
You: open notepad and type hello world
Jarvis: Opening notepad.
-> {'action': 'open_app', 'name': 'notepad'}
-> {'action': 'wait', 'seconds': 2}
-> {'action': 'type_text', 'text': 'hello world'}
You: exit
```

## Setup and maintenance commands

| Command | Purpose |
| --- | --- |
| `powershell -ExecutionPolicy Bypass -File .\setup.ps1` | Create `.venv` and install dependencies. |
| `.\run.ps1` | Launch from `.venv`, forwarding flags. |
| `python -m py_compile jarvis.py hud.py` | Syntax check; also run by CI. |
| `ruff check .` | Lint with the config in `pyproject.toml` (dev dependency). |
| `python -m unittest discover -s tests -v` | Run the HUD unit tests. |
| `python doctor.py` | Check packages, GPU, `espeak-ng` and HUD port availability. |

## Environment variables

The application reads no configuration from the environment; settings live in `jarvis.py` (see
[Configuration](CONFIGURATION.md)). Two third-party variables are still useful:

| Variable | Effect |
| --- | --- |
| `HF_HOME` | Moves the Hugging Face model cache, for example to another drive. |
| `CUDA_VISIBLE_DEVICES` | Restricts which GPU PyTorch sees. |

## Exit behaviour

`Ctrl+C` prints a short goodbye, stops the HUD and exits cleanly. The spoken `exit` action and the
typed `exit`/`quit` commands do the same. The process exits with status `0` in those cases.
