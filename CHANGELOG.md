# Changelog

Notable changes to J.A.R.V.I.S, newest first. The project is versioned by date rather than by
release tags; entries are reconstructed from the commit history.

## 2026-11-29

### Added

- Deep-dive documentation: voice pipeline, configuration reference, HUD reference, development
  guide and FAQ under `docs/`.
- GitHub Actions workflow that syntax-checks `jarvis.py` and `hud.py` on every push and pull
  request.
- `pyproject.toml` with a conservative `ruff` configuration and `requirements-dev.txt`.
- `.gitattributes` for consistent line endings across the repository.

### Changed

- README setup and run sections now document `setup.ps1` and `run.ps1` alongside the manual
  commands.

## 2026-11-28

### Added

- `setup.ps1` and `run.ps1` Windows helpers for creating the environment and launching with
  forwarded flags.
- `CONTRIBUTING.md`, `SECURITY.md`, bug/feature issue templates and a pull-request template.
- `docs/ADDING-ACTIONS.md`, a step-by-step guide to extending the action whitelist.
- `.editorconfig` and `.python-version` (Python 3.12).

### Changed

- README gained status badges and a table of contents.

## 2026-11-21

### Documentation

- Described the LLM load and fallback path.
- Documented exactly which windows `close_window` refuses to close.

## 2026-11-20

### Documentation

- Documented reply parsing and error handling.
- Explained speech output and its `pyttsx3` fallback.
- Described the local voice pipeline.

## 2026-11-19

### Documentation

- Documented scroll speed presets.
- Explained window name aliases.
- Documented the JSON payload for each common action.

## 2026-11-18

### Documentation

- Listed all 48 whitelisted actions by area.
- Added Instagram username and app-alias troubleshooting rows.

## 2026-11-17

### Documentation

- Documented the HUD: port range, SSE events and show/hide toggles.

## 2026-11-14

### Documentation

- Expanded the README with architecture, example commands and configuration.
- Documented configurable settings and their defaults.

## 2026-11-12

### Documentation

- Documented the safety model: action whitelist, protected windows, UAC and the panic switch.

## 2026-11-11

### Documentation

- Added a troubleshooting section to the README.

## 2026-11-10

### Added

- Project layout table in the README.

### Changed

- Ignore backup and editor files, and stop tracking `hud.html.bak`.

## 2026-10-18

### Added

- Voice-reactive audio waveform visualiser in the HUD.
- Advanced voice commands: system power, window management, settings, clipboard and browser
  actions.

### Removed

- The floating desktop orb and its `orb.py` module.

## 2026-10-17

### Added

- Initial commit: local wake word, speech-to-text, JSON action dispatch and text-to-speech.
