# Documentation

The [root README](../README.md) is the place to start. These pages go deeper into specific areas.

## Using J.A.R.V.I.S

| Page | What it covers |
| --- | --- |
| [Configuration](CONFIGURATION.md) | Every setting, alias and protected title, and where to change it. |
| [Command line](CLI.md) | `--text`, `--no-hud`, setup commands and environment variables. |
| [Models](MODELS.md) | Which model runs where, VRAM guidance, cache location and swapping models. |
| [HUD](HUD.md) | Endpoints, SSE events, the stats panel and troubleshooting. |
| [FAQ](FAQ.md) | Short answers about offline use, privacy, hardware and safety. |
| [Troubleshooting](TROUBLESHOOTING.md) | Symptom → cause → fix for audio, models, actions, HUD and performance. |

## Understanding the system

| Page | What it covers |
| --- | --- |
| [Voice pipeline](VOICE-PIPELINE.md) | Wake word, recording, transcription, planning, speech and failure paths. |
| [Architecture](ARCHITECTURE.md) | Module responsibilities, startup sequence, threads and error boundaries. |
| [Action reference](ACTIONS-REFERENCE.md) | All 48 whitelisted actions with payloads and handler names. |

## Contributing

| Page | What it covers |
| --- | --- |
| [Development](DEVELOPMENT.md) | Environment, checks, repository layout and debugging tips. |
| [Adding an action](ADDING-ACTIONS.md) | Step-by-step template for a new capability. |
| [Contributing](../CONTRIBUTING.md) | Workflow, conventions and pull-request checklist. |
| [Security policy](../SECURITY.md) | Threat model and private vulnerability reporting. |

## Conventions used here

- Paths are written from the repository root.
- Commands are PowerShell unless stated otherwise.
- `python` means the interpreter inside `.venv` when the environment is active.
- “Whitelisted action” means a key in the `ACTIONS` dictionary in `jarvis.py`.
