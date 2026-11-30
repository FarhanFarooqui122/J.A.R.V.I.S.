# Architecture

J.A.R.V.I.S is intentionally small: two Python modules and one HTML page. The design goals are
local-only processing, a fixed action whitelist, and no build step.

## Modules

| Module | Responsibility |
| --- | --- |
| `jarvis.py` | Settings, model loading, wake word, recording, transcription, planning, `ACTIONS`, dispatch and speech. |
| `hud.py` | Loopback HTTP server, SSE event stream and the Edge/HUD window lifecycle. |
| `hud.html` | The interface itself; plain HTML/CSS/JS, served by `hud.py`. |
| `setup.ps1` / `run.ps1` | Windows environment creation and launch helpers. |
| `doctor.py` | Read-only environment check (packages, espeak-ng, GPU, HUD port). |

## Startup sequence

```text
import jarvis
  ├── load settings and dictionaries (APPS, WINDOW_ALIASES, ...)
  ├── load Whisper (CPU), openWakeWord, Qwen (GPU with fallback) and Kokoro
  ├── define action handlers and the ACTIONS whitelist
  └── define SYSTEM prompt and the loops

python jarvis.py [--text] [--no-hud]
  ├── parse arguments
  ├── hud.start() unless --no-hud
  ├── text_loop() or voice_loop()
  └── finally: hud.stop()
```

Model loading happens at import time, which is why the first command can take a while and why
`--help` is not useful for a quick check.

## Runtime threads

| Thread | Started by | Purpose |
| --- | --- | --- |
| Main | process start | Audio loop or text loop; runs planning and dispatch synchronously. |
| HUD server | `hud.start()` | Daemon `ThreadingHTTPServer` serving the page, SSE and stats. |
| Level pulse | `speak()` | One short-lived daemon per audio segment, emitting `level` events while it plays. |
| Auto-scroll | `scroll(continuous=true)` | Daemon that repeats wheel notches until `stop_scroll` or the timeout. |

Actions are dispatched on the main thread, so a slow action delays the next command. This is
deliberate: ordering between actions is part of the plan.

## Data flow

```text
mic → wake word → calibrate → record → Whisper → think()
     → {"say", "actions"} → run_command() → ACTIONS[name](dict)
     → optional speech → HUD events
```

1. `think()` builds the prompt from `SYSTEM` and the transcript, calls Qwen and parses one JSON
   object. A parse failure is reported as an error rather than guessed at.
2. `run_command()` speaks `say`, then walks `actions` in order.
3. `exit` is intercepted before the `ACTIONS` lookup.
4. Each handler runs inside a `try/except`; a failure is printed and the remaining actions still
   run.
5. The HUD receives `state`, `level`, `user`, `jarvis` and `action` events through `hud.emit()`.

## Error boundaries

| Boundary | Behaviour |
| --- | --- |
| Planning | Invalid JSON → HUD `error`, spoken apology, loop continues. |
| Dispatch | Unknown action → printed and skipped. |
| Handler | Exception → printed, next action runs. |
| Speech | Kokoro/pyttsx3 failure → printed, state returns to `idle`. |
| Shutdown | `KeyboardInterrupt` and `exit` reach the `finally` block, which stops the HUD. |

## Safety boundaries

- The model cannot execute arbitrary code or shell commands: only keys in `ACTIONS` are callable.
- `close_window` consults `PROTECTED_TITLES`.
- Elevated commands go through Windows UAC.
- `pyautogui.FAILSAFE` aborts automated input when the mouse hits a screen corner.
- The HUD server binds `127.0.0.1` only.

## Extension points

| Want to... | Change |
| --- | --- |
| Add a capability | Handler + `ACTIONS` entry + `SYSTEM` line; see [Adding an action](ADDING-ACTIONS.md). |
| Teach an app alias | `APPS` |
| Teach a window alias | `WINDOW_ALIASES` |
| Change model or voice | `LLM_MODEL`, `WHISPER_MODEL`, `TTS_VOICE` |
| Change scroll feel | `SCROLL_CLICKS`, `SCROLL_DELAY` |
| Change the interface | `hud.html` and the events emitted by `jarvis.py` |

## Non-goals

- Cloud inference or telemetry.
- A plugin system that loads third-party code at runtime.
- Arbitrary command execution, even behind a confirmation prompt.
- Cross-platform support; the action layer targets Windows.
