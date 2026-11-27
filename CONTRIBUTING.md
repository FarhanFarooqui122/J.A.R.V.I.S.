# Contributing to J.A.R.V.I.S

Thanks for helping improve J.A.R.V.I.S. This guide covers the local workflow and the conventions the project follows.

## Before you start

- Windows 10/11 and Python 3.12 (see `.python-version`).
- Read the [README](README.md) for the voice pipeline, configuration and safety model.
- Search existing issues before opening a new one.

## Local setup

```powershell
git clone <your-fork-url>
cd J.A.R.V.I.S
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

Then install [espeak-ng](https://github.com/espeak-ng/espeak-ng/releases) and start the assistant:

```powershell
.\run.ps1 --text     # no microphone required
.\run.ps1            # voice mode
```

## Project conventions

- **Python 3.12**, 4-space indentation, standard library first.
- Runtime configuration lives at the top of `jarvis.py`; keep new settings there and document them in the README configuration table.
- Every capability must be an entry in the `ACTIONS` whitelist and must be described in the `SYSTEM` prompt. Never add an arbitrary shell-execution action.
- Keep the HUD dependency-free (`hud.py` uses only the standard library; `psutil` stays optional).
- Prefer small, focused commits. Conventional prefix: `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`.

## Adding a new ability

See [docs/ADDING-ACTIONS.md](docs/ADDING-ACTIONS.md) for a step-by-step template that covers the handler, the `ACTIONS` entry and the `SYSTEM` prompt line.

## Verification

There is no automated test suite. Before opening a pull request:

1. `python -m py_compile jarvis.py hud.py` — syntax check.
2. `.\run.ps1 --text` — exercise the command pipeline without a microphone.
3. Confirm the HUD still renders and the action does what it claims.
4. Update the README if user-facing behaviour changes.

## Security

J.A.R.V.I.S can control the mouse, keyboard and windows. Do not add features that bypass the action whitelist, silently run shell commands, or close protected applications. Report sensitive issues privately as described in [SECURITY.md](SECURITY.md).

## Pull requests

Describe the problem, the approach and how you verified it. Keep unrelated refactors out of the same change.
