# J.A.R.V.I.S

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform Windows](https://img.shields.io/badge/Platform-Windows-0078D4?style=for-the-badge&logo=windows&logoColor=white)](#requirements)
[![Runs Locally](https://img.shields.io/badge/Runs-100%25%20Local-2ea44f?style=for-the-badge)](#safety-and-privacy)

A fully local, offline Jarvis-style voice assistant for Windows. Talk to your laptop and it opens apps, searches the web, controls windows, types for you, and answers questions — with a Tony Stark-style HUD.

Everything runs on your machine: wake word, speech-to-text, the language model and text-to-speech. No audio or transcript ever leaves the PC.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Setup](#setup)
- [Run](#run)
- [Example commands](#example-commands)
- [Voice pipeline](#voice-pipeline)
- [Supported actions](#supported-actions)
- [Action payloads](#action-payloads)
- [How replies are handled](#how-replies-are-handled)
- [Project layout](#project-layout)
- [Development checks](#development-checks)
- [Configuration](#configuration)
- [HUD](#hud)
- [Safety and privacy](#safety-and-privacy)
- [Adding a new ability](#adding-a-new-ability)
- [Adding a new action (deep dive)](docs/ADDING-ACTIONS.md)
- [Troubleshooting](#troubleshooting)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Documentation index](docs/README.md)
- [Notes](#notes)

```text
microphone
   │
   ▼
openWakeWord ("Hey Jarvis")
   │
   ▼
faster-whisper (speech-to-text)
   │
   ▼
Qwen2.5-3B-Instruct, 4-bit (JSON only)
   │
   ▼
Python action dispatcher (fixed whitelist)
   │
   ├──▶ Windows / browser actions
   └──▶ Kokoro (text-to-speech)
```

The model replies with JSON only, for example:

```json
{"say": "Opening Chrome.", "actions": [{"action": "open_app", "name": "chrome"}]}
```

Python executes each action from the whitelist in `ACTIONS` (`jarvis.py`). There is deliberately **no "run any shell command" action**.

## Features

**Voice loop**
- Wake word "Hey Jarvis", then keeps listening until you say "go to sleep"
- Optional 8-second follow-up window after each command
- Works without a microphone via `--text`

**Apps, web and search**
- Open apps, websites and common folders (Downloads, Documents, Desktop, …)
- Google and YouTube search in your existing browser window
- Browser control: new/close/reopen/switch tabs, refresh, back/forward, zoom, bookmarks, history, downloads, incognito

**Windows control**
- Switch, close, maximize, restore and snap windows
- Minimize/restore everything, show desktop, task view, action center, fullscreen
- Protected-window list so it can't close PowerShell, Terminal, VS Code or itself
- Settings pages, Control Panel, Device Manager, Task Manager, elevated Command Prompt

**Input and media**
- Type text, press key combinations, copy/paste/cut, select all, undo/redo
- Screenshots, volume up/down/mute, media play/pause/next/previous
- Continuous auto-scroll (up/down/left/right/top/bottom) with a stop command
- Lock screen, shutdown/restart/sleep/hibernate, empty Recycle Bin
- System info and IP address read from the machine
- Instagram sections (messages, explore, reels, notifications, profile, saved) and next/previous reel

**HUD**
- Local web page (`hud.py` + `hud.html`) showing state, transcript and live voice levels

## Requirements

- Windows 10/11, Python 3.12
- NVIDIA GPU with 4 GB VRAM recommended (falls back to a smaller model if the 4-bit load fails)
- [espeak-ng](https://github.com/espeak-ng/espeak-ng/releases) (required by Kokoro)

## Setup

### Quick start (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
.\run.ps1
```

`setup.ps1` creates `.venv`, upgrades pip, installs the CUDA 12.6 PyTorch wheel and the runtime requirements. `run.ps1` launches Jarvis from that environment and forwards any flags.

### Manual setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install torch --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
```

Install the espeak-ng `.msi` before the first run, otherwise Kokoro falls back to `pyttsx3`.

The first launch downloads the Qwen and Kokoro models; the first voice-mode run also downloads openWakeWord
and Whisper, so give it a few minutes.

## Run

```powershell
python jarvis.py            # voice mode: say "Hey Jarvis"
python jarvis.py --text     # type commands instead
python jarvis.py --no-hud   # without the HUD window
```

Or use the helper script, which forwards any of the flags above:

```powershell
.\run.ps1 --text
```

> **Command Prompt (`cmd.exe`) note:** cmd does not execute `.ps1` scripts; typing `.\run.ps1` there opens
> the script in an editor. From cmd use `powershell -ExecutionPolicy Bypass -File .\run.ps1` (put flags after
> the script name), or run `.venv\Scripts\python.exe jarvis.py` directly.

### CLI flags and exit behaviour

`jarvis.py` accepts only two flags: `--text` skips microphone capture and reads typed commands (`exit`,
`quit` or EOF ends the loop), while `--no-hud` skips both the HUD server and window. `run.ps1` forwards all
arguments and returns `jarvis.py`'s exit code. Models load at import time, before arguments are parsed, so
`--help` still pays the full startup cost.

`Ctrl+C` prints `Bye.`, stops the HUD and exits normally; typed `exit`/`quit`, EOF in text mode and the
spoken `exit` action do the same. Fatal errors are not swallowed, so Python's non-zero exit status is
preserved while the `finally` block still stops the HUD. See [docs/CLI.md](docs/CLI.md) for a sample
`--text` session.

### Environment variables

The app itself reads no environment variables; all settings are Python constants in `jarvis.py`. Two
third-party variables are still useful:

| Variable | Effect |
| --- | --- |
| `HF_HOME` | Moves the Hugging Face cache used by Whisper, Qwen and Kokoro. |
| `CUDA_VISIBLE_DEVICES` | Restricts which NVIDIA GPU PyTorch sees. |

## Example commands

| Say this | What happens |
| --- | --- |
| "Hey Jarvis, open Chrome and search for biryani in Pune" | Opens a Google search |
| "Play lofi on YouTube" | Opens YouTube results for `lofi` |
| "Open Notepad and type hello world" | Launches Notepad and types the text |
| "Turn the volume down" | Presses the volume-down key |
| "Switch to Visual Studio Code" | Focuses the matching window |
| "Scroll down and keep going" | Continuous auto-scroll until "stop scrolling" |
| "Go to my Instagram messages" | Opens Instagram Direct |
| "Take a screenshot" | Saves a screenshot |
| "What's my IP address?" | Answers from the system |
| "Go to sleep" | Stops listening until the next wake word |

## Voice pipeline

Everything up to the LLM runs locally on the CPU:

| Stage | Detail |
| --- | --- |
| Wake word | openWakeWord, model `hey_jarvis` (ONNX). Triggers when the score passes `WAKE_THRESHOLD` (0.5); scores above 0.15 are printed so you can see how close it was |
| Calibration | The first second of mic audio sets the voice threshold to `max(300, mean × 2.5)` |
| Recording | 80 ms frames (`CHUNK = 1280` samples at 16 kHz). Waiting for speech to start is `FOLLOWUP_SECONDS` (8 s), except the first try after the wake word when `ALWAYS_LISTEN` is off uses 4 s; the whole capture is capped at 10 s (`MAX_RECORD_SECONDS`). Once speech starts, recording ends after 1.2 s of quiet (`SILENCE_SECONDS`) |
| Transcription | Whisper `small`, CPU, `int8` |
| Staying awake | `ALWAYS_LISTEN = True` keeps him taking commands after "Hey Jarvis" until a `SLEEP_PHRASES` match ("go to sleep", "stop listening", "standby", "sleep mode"). `False` waits 4 s for the first command and then `FOLLOWUP_SECONDS` between commands; a silent window returns to wake-word standby |

The mic is stopped while Jarvis speaks so he cannot transcribe himself, and `--text` skips this whole
pipeline in favour of typed commands.

### Capturing and transcribing

`listen_once()` sets the HUD to `listening`, asks `record_command()` for audio, then passes it to
`transcribe()`. Clips whose peak amplitude is below `0.01` are ignored before transcription, so silence
never becomes invented words; clips above that threshold are rescaled toward a 0.9 peak with at most a 10×
boost. Whisper runs with `language="en"`, `beam_size=5`, VAD filtering, `condition_on_previous_text=False`
and a short command prompt (`STT_HINT`) to steer it toward the expected vocabulary. Segments with
`no_speech_prob >= 0.6` are dropped, and a transcript shorter than two characters counts as nothing heard.

### Speech output

`speak()` prints the line, tells the HUD it is `speaking`, then plays it:

1. **Kokoro** (when installed) synthesises segment by segment; each one is played at 24 kHz and the call
   blocks until it finishes, so long replies play in order rather than overlapping.
2. **pyttsx3** is the fallback if Kokoro fails to import — it uses the system voice, so `TTS_VOICE`
   (`bm_george`) has no effect there.

A background thread streams loudness and frequency-band energy to the HUD while audio plays. Any playback
error is caught, printed as `(speech failed)`, and the HUD returns to `idle` — a failed sentence never
stops the action loop.

## Supported actions

48 whitelisted actions in total, grouped by what they touch:

| Area | Actions |
| --- | --- |
| Apps, sites, folders | `open_app`, `open_website`, `google_search`, `youtube_search`, `open_folder` |
| Typing & clipboard | `type_text`, `press_keys`, `clipboard_copy`, `clipboard_paste`, `clipboard_cut`, `select_all`, `undo`, `redo` |
| Windows | `switch_window`, `close_window`, `minimize_all`, `restore_all`, `window_maximize`, `window_restore`, `window_snap`, `show_desktop`, `toggle_fullscreen`, `task_view` |
| Browser tabs | `close_tab`, `switch_tab`, `reopen_tab`, `new_tab`, `browser_action`, `browser_type` |
| Scrolling | `scroll`, `stop_scroll` |
| Media & screen | `volume`, `media`, `screenshot`, `lock_screen`, `wait` |
| Instagram | `instagram`, `reel` |
| System | `system_power`, `empty_recycle_bin`, `system_info`, `ip_address`, `action_center`, `open_settings_page`, `open_control_panel`, `open_device_manager`, `open_task_manager`, `open_command_prompt_admin` |

The model never calls a function directly — it emits a JSON action that has to match a key in `ACTIONS`,
which is why a new ability is a three-step change (see "Adding a new ability").

## Action payloads

The shapes the model is allowed to send (from the `SYSTEM` prompt in `jarvis.py`):

| Action | Payload |
| --- | --- |
| `open_app` | `{"action": "open_app", "name": "<app name>"}` |
| `open_website` | `{"action": "open_website", "url": "<url>"}` |
| `google_search` | `{"action": "google_search", "query": "<text>"}` |
| `youtube_search` | `{"action": "youtube_search", "query": "<text>"}` |
| `open_folder` | `{"action": "open_folder", "path": "<downloads\|documents\|desktop\|pictures\|music\|videos\|full path>"}` |
| `type_text` | `{"action": "type_text", "text": "<text>", "search_box": <optional>, "enter": <optional>}` |
| `press_keys` | `{"action": "press_keys", "keys": ["ctrl", "t"]}` |
| `volume` | `{"action": "volume", "direction": "up\|down\|mute"}` |
| `media` | `{"action": "media", "key": "playpause\|nexttrack\|prevtrack"}` |
| `wait` | `{"action": "wait", "seconds": 2}` |
| `screenshot` / `lock_screen` | `{"action": "screenshot"}` — no extra fields |

Every reply also carries a `say` string, which is what gets spoken back to you.

### Validation and defaults

Handlers pass model fields through the pure helpers in `action_utils.py`:

| Helper | Behaviour |
| --- | --- |
| `extract_json_object(text)` | Returns the first complete JSON object found in a string (ignoring prose and malformed braces), or `None`. |
| `normalize_plan(payload)` | Coerces a reply into `{"say": str, "actions": [dict]}`: non-dict payloads yield empty `say`/`actions`, non-string `say` becomes `""`, a non-list `actions` becomes `[]`, and only dict actions with a non-blank string `action` survive. Surrounding whitespace is stripped from each surviving action name, so `" open_app "` dispatches as `open_app`. |
| `normalize_web_url(value)` | Requires a string; strips it, rejects blanks, embedded whitespace, single/double quotes, backslashes and ASCII control characters (including DEL), adds `https://` when no scheme is present (so `host:port` works), allows only `http`/`https` with a hostname and a valid port, and rejects non-web schemes such as `javascript:`, `mailto:` and `ftp:`. Malformed IPv6 brackets, hostless netlocs (such as `https://:80`) and invalid ports return `""` instead of raising. |
| `normalize_volume_direction(value)` | Lowercases `up`/`down`/`mute`; missing (`None`) defaults to `up`; unknown values return `None`. |
| `normalize_scroll_direction(value)` | Lowercases `up`/`down`/`left`/`right`/`top`/`bottom`; missing defaults to `down`; unknown values return `None`. |
| `normalize_keys(value)` | Accepts `"ctrl+t"` or a list/tuple; lowercases and strips parts, drops non-string list entries, and returns a 1–4 key list or `[]`. |
| `as_bool(value)` | True for `True`, non-zero numbers, and strings `1`/`true`/`yes`/`on` (case-insensitive); false for everything else. |
| `coerce_int(value)` | Returns an int for ints, whole-number floats and integer strings; rejects bools, fractions and non-numeric values (`None`). |
| `normalize_instagram_user(value)` | For strings only, strips surrounding whitespace, leading `@` characters and internal spaces, then accepts 1–30 characters from `[A-Za-z0-9._]`; otherwise returns `""`. |
| `is_safe_app_name(value)` | Returns `True` only for a string of letters, digits, spaces, `.`, `_`, `+` and `-` after stripping; used before launching a raw app name that missed `APPS` and fuzzy matching, so quotes, shell metacharacters, path separators and control characters are refused. |
| `is_protected_title(title, protected_titles)` | Lowercases the title, drops every non-alphanumeric character and returns `True` when any compacted protected term is a substring; used by `close_window` so `J.A.R.V.I.S`, `Power Shell` and `Visual Studio Code - main.py` match despite punctuation and spacing. |
| `quick_answer(text, now=None)` | Returns a direct clock answer ("It's 9:05 PM."), date answer ("Today is Wednesday, 30 December 2026.") or combined answer for recognised clock/calendar questions; returns `None` for anything else, including event or place questions such as "what time is the meeting" or "what time is it in London". |

### Opening apps, sites and folders

`open_app` lowercases and strips `name`; a blank name asks "Which app should I open?" It looks up `APPS`,
which includes `chrome` / `browser` / `google chrome`, `edge`, `firefox`, `notepad`, `calculator`, `paint`,
`vs code` / `vscode` / `code` / `visual studio code`, `spotify`, `explorer` / `file explorer`, `terminal`,
`command prompt` / `cmd`, `powershell`, `word`, `excel`, `powerpoint`, `settings` and `task manager`. An exact
miss tries `difflib` fuzzy matching (cutoff 0.75); if that also fails, the raw spoken name is launched only
when `is_safe_app_name()` accepts it — letters, digits, spaces, `.`, `_`, `+` and `-`, with no quotes, shell
metacharacters, path separators or control characters. An unsafe name gets "I can't find an app called
<name>." without running anything, and a non-zero launch result says the same.

`open_folder` accepts the six named folders (`downloads`, `documents`, `desktop`, `pictures`, `music`,
`videos` under the user profile) or any typed path, and opens it with `explorer`; a blank path asks "Which
folder should I open?"

`open_website` normalises the URL with `normalize_web_url()` and opens it through `BROWSER` using
`start "" <browser> "<url>"`; if that command fails, it falls back to `webbrowser.open()`. The quote,
backslash, control-character and whitespace checks in `normalize_web_url()` keep a crafted value from
escaping that quoted shell argument; an invalid or unsafe URL gets "That doesn't look like a web address."
Malformed hosts and ports (unterminated IPv6 brackets, hostless netlocs or bad port numbers) are rejected
with that spoken reply instead of raising a parsing error. Google and YouTube searches build their usual
search URLs and open them the same way.

### Typing, key combos, clipboard and editing

`type_text` waits 0.5 s, then refuses to type into a PowerShell, Command Prompt or Jarvis window
(`"powershell"` / `"command prompt"` in the title, or a title starting with `j.a.r.v.i.s`), speaking
"Click the window you want me to type in first." With `search_box: true` it presses `/` to focus a site's
search box and waits 0.3 s — skipped on a New Tab page. It writes `text` at a 0.02 s interval and presses
Enter when `enter: true` is truthy.

`press_keys` accepts a chord string such as `"ctrl+t"` or a list, normalises it to 1–4 keys, and calls
`pyautogui.hotkey`; an empty or invalid combination gets "I need a valid key combination."

Clipboard and editing actions take no extra fields:

| Action | Keys | Spoken reply |
| --- | --- | --- |
| `clipboard_copy` | Ctrl+C | "Copied." |
| `clipboard_paste` | Ctrl+V | "Pasted." |
| `clipboard_cut` | Ctrl+X | "Cut." |
| `select_all` | Ctrl+A | "Selected all." |
| `undo` | Ctrl+Z | "Undone." |
| `redo` | Ctrl+Y | "Redone." |

### Volume, media, waiting and screenshots

| Action | Behaviour |
| --- | --- |
| `volume` | `direction` is normalised to `up` / `down` / `mute`; an omitted direction defaults to `up`, while an unknown one gets an error. `mute` presses the mute key once; `up` / `down` repeat `steps` times (`5` by default, clamped to 1–50; non-numeric values fall back to 5). |
| `media` | `key` is `playpause` (default), `nexttrack` or `prevtrack`; missing or unknown keys fall back to `playpause`. |
| `wait` | Sleeps for `seconds` (float, default `1`, clamped to 0–10; invalid values use `1`). |
| `screenshot` | Saves `jarvis_<unix timestamp>.png` into the user's `Pictures` folder, creating it if needed, with no spoken reply. |

### Window matching and window controls

`find_window(name)` translates through `WINDOW_ALIASES` when the name is known, then checks non-empty window
titles for a case-insensitive substring match in window order. If none match, it falls back to
`difflib.get_close_matches` (cutoff 0.5). `switch_window` asks if `name` is blank and says it can't find the
window when nothing matches; on success it restores a minimized window and activates it. `close_window`
rules are under [Window closing](#window-closing).

| Action | Effect |
| --- | --- |
| `window_maximize` / `window_restore` | Maximizes or restores the active window; reports if there is no active window or the call fails. |
| `window_snap` | `side: "left"` (default) sends Win+Left; `"right"` sends Win+Right; anything else asks for left or right. |
| `minimize_all` | Sends Win+M. |
| `restore_all` | Sends Win+Shift+M. |
| `show_desktop` | Sends Win+D. |
| `toggle_fullscreen` | Presses F11. |
| `task_view` | Sends Win+Tab. |
| `action_center` | Sends Win+A. |

### Browser tabs and controls

Tab actions need a supported browser window (`BROWSER_TAGS`: Chrome, Edge, Firefox, Brave or Opera). If
none is open, they say "I don't see a browser window." `new_tab` opens Google instead when no browser exists;
otherwise it sends Ctrl+T.

| Action | Behaviour |
| --- | --- |
| `close_tab` | `number` (1–8) takes precedence over `name`; with neither, it closes the active tab. A `name` searches by cycling up to 40 tabs with Ctrl+Tab, stopping after a full loop; closing sends Ctrl+W. Out-of-range numbers say tabs one to eight only. |
| `switch_tab` | `direction` (`next` / `previous`) takes precedence over `number` (1–9, with 9 jumping to the last tab), then `name` (same cycling search). |
| `reopen_tab` | Sends Ctrl+Shift+T. |
| `browser_action` | `cmd`: `refresh` (Ctrl+R), `back` (Alt+Left), `forward` (Alt+Right), `zoom in` (Ctrl+=), `zoom out` (Ctrl+-), `zoom reset` (Ctrl+0), `bookmark` (Ctrl+D), `history` (Ctrl+H), `downloads` (Ctrl+J), `incognito` (Ctrl+Shift+N). Any other value gets a spoken error. |
| `browser_type` | `target: "youtube"` / `"yt"` opens YouTube results for `text`. Any other target uses the Chrome/omnibox path: focus or open a browser, open a new tab, type into the address bar and press Enter. Empty `text` asks what to type. |

### Instagram and reels

The `instagram` action takes `section` (default `home`) and an optional `user`.

- If `user` is non-empty, it is validated with `normalize_instagram_user()`; a valid name opens that profile
  instead of the requested section, while an invalid one gets a spoken error.
- `profile` and `saved` open your own pages and require `INSTAGRAM_USER` in `jarvis.py`; without it Jarvis
  says "Set your Instagram username in the config first." `saved` uses `/saved/`.
- Built-in sections: `home` (`/`), `messages` (`/direct/inbox/`; `dms` and `inbox` are also accepted),
  `explore` (`/explore/`), `reels` (`/reels/`) and `notifications` (`/accounts/activity/`). An unknown
  section gets a spoken error.

`reel` brings a supported browser window to the front, then sends Down for `next` (the default) and Up for
`previous`; without a browser from `BROWSER_TAGS` it says it doesn't see a browser window.

### Power, recycle bin and system info

`system_power` uses `mode`, with aliases in parentheses:

| `mode` | Effect |
| --- | --- |
| `shutdown` (`shut down`) | Runs `shutdown /s /t 60` — 60 seconds to cancel. |
| `restart` (`reboot`) | Runs `shutdown /r /t 60`. |
| `sleep` | Runs `rundll32.exe powrprof.dll,SetSuspendState 0,1,0`. |
| `hibernate` | Runs `shutdown /h`. |
| `cancel` (`abort`) | Runs `shutdown /a` to abort a pending shutdown. |

`empty_recycle_bin` runs PowerShell `Clear-RecycleBin -Force -ErrorAction SilentlyContinue` and reports
success or failure. `lock_screen` calls `LockWorkStation` with no spoken confirmation. `system_info` needs
`psutil` and reads a one-shot CPU sample (0.2 s), RAM, C: disk usage and optional battery percentage/plugged
state. `ip_address` opens a UDP socket to `8.8.8.8:80` and reports the local interface address Windows
selects; failures produce a short spoken error instead of raising.

### Settings pages and system tools

`open_settings_page` accepts `network`, `wifi`, `sound`, `display`, `apps`, `privacy`, `accounts`, `time`,
`update`, `bluetooth` or `personalization`, maps each to its `ms-settings:` page, and falls back to a close
alias match (cutoff 0.6). An unknown page makes Jarvis say it doesn't know that settings page.

| Action | Behaviour |
| --- | --- |
| `open_control_panel` | Runs `control`. |
| `open_device_manager` | Runs `devmgmt.msc`. |
| `open_task_manager` | Runs `taskmgr`. |
| `open_command_prompt_admin` | Starts `cmd` with `-Verb RunAs`; Windows shows the normal UAC prompt. |

## How replies are handled

`think()` asks Qwen for at most 200 new tokens (greedy decoding), then `extract_json_object()` scans the
reply for the first complete JSON object, ignoring prose and malformed braces. If none is found, the raw
reply (first 200 characters) becomes `say` with an empty `actions` list. A valid object is passed through
`normalize_plan()` before dispatch, so the failure modes are short. Action names are trimmed first, so a
whitespace-padded value such as `" open_app "` still reaches its handler; lookup itself remains case-sensitive.

| Case | What happens |
| --- | --- |
| Reply has no complete JSON object | The whole reply (first 200 characters) becomes `say`, with no actions and no HUD error |
| Model call raises | `run_command()` catches the exception, turns the HUD to `error` and says "Sorry, I didn't catch that properly." |
| Unknown action name | Logged as `Unknown action:` and skipped — the remaining actions in the list still run |
| An action raises | Logged as `Action failed:`, he says "That one failed.", and carries on with the next action |

Direct clock and calendar questions are answered locally by `quick_answer()` from the system clock:
time questions such as "what time is it", "what's the time?", "tell me the time", "current time" or
"time please" return "It's 7:42 PM."; date/day questions such as "what's today's date", "what date is
it", "what day is it" or "today's date" return "Today is Friday, 20 November 2026."; combined forms
such as "what's the date and time" return "It's 7:42 PM on Friday, 20 November 2026." Leading
"Hey Jarvis"/"please" and a trailing "please" are ignored, and curly apostrophes are accepted.
Anything else — including questions about an event or another place ("what time is the meeting",
"what time is it in London") and ordinary commands — goes to the LLM as normal.

## Project layout

| Path | Purpose |
| --- | --- |
| `jarvis.py` | Entry point: wake word, STT, LLM prompt, action dispatch, TTS, settings |
| `action_utils.py` | Pure validators and helpers for model JSON, URLs, app names, window titles, time/date answers, key combinations, booleans and integers |
| `hud.py` | Serves the HUD on `127.0.0.1` and streams live events to it |
| `hud.html` | HUD front-end (no build step, opened by `hud.py`) |
| `setup.ps1` | Creates `.venv`, installs the CUDA PyTorch wheel and runtime requirements |
| `run.ps1` | Launches `jarvis.py` from `.venv` and forwards command-line flags |
| `doctor.py` | Read-only environment check for Python, packages, espeak-ng, CUDA and HUD ports |
| `check.ps1` | Runs the CI checks locally: `py_compile`, Ruff and the unit tests |
| `requirements.txt` | Runtime Python dependencies (PyTorch is installed separately) |
| `requirements-dev.txt` | `ruff>=0.6` for local checks and CI |
| `pyproject.toml` | Tooling-only Ruff config (Python 3.12, line length 100); the app runs from source |
| `.pre-commit-config.yaml` | Optional local hooks for Ruff and the unit tests |
| `tests/` | Unit tests for `action_utils.py`, `doctor.py` and `hud.py` (87 tests) |
| `docs/` | Deep-dive guides: configuration, CLI, models, HUD, architecture, voice pipeline, troubleshooting, adding actions and action reference |
| `.github/` | CI workflow, Dependabot config, pull-request template and bug/feature issue templates |
| `CONTRIBUTING.md` | Contribution workflow and conventions |
| `SECURITY.md` | Security model, scope and private vulnerability-reporting steps |
| `CHANGELOG.md` | Dated history of notable changes |
| `.editorconfig` | UTF-8/LF conventions; 4-space Python and PowerShell, 2-space HTML/CSS/JS/JSON/YAML |
| `.gitattributes` | Normalises text to LF, checks out PowerShell/batch scripts as CRLF and marks binary assets |
| `.python-version` | Python 3.12 |
| `.gitignore` | Keeps `.venv/`, caches, `.env`, logs, outputs, backups and editor files out of git |

### Runtime threads and error boundaries

Models load at import time, before command-line arguments are parsed, so startup can take a while on the
first run. After startup:

| Thread | Started by | Role |
| --- | --- | --- |
| Main | process start | Voice or text loop; `think()` planning and action dispatch run synchronously in order. |
| HUD server | `hud.start()` | Daemon `ThreadingHTTPServer` serving the page, `/events`, `/stats`, `/show` and `/hide`. |
| Level pulse | `speak()` | One short-lived daemon per Kokoro audio segment emits `level` (with `bands`) to the HUD. |
| Auto-scroll | `scroll(..., continuous=true)` | Daemon repeats wheel notches until `stop_scroll`, the next command clears the event, or the 90-second safety cap expires. |

Error boundaries:

| Boundary | Behaviour |
| --- | --- |
| Model call | An exception from `think()` is caught by `run_command()`, HUD state becomes `error`, and Jarvis says "Sorry, I didn't catch that properly." |
| Unknown action | Logged as `Unknown action:` and skipped; remaining actions still run. |
| Action handler | Exception is logged as `Action failed:`; Jarvis says "That one failed." and continues with the next action. |
| Speech | Any Kokoro/pyttsx3 error prints `(speech failed)` and resets HUD state to `idle`. |
| Shutdown | `Ctrl+C`, spoken `exit` and typed `exit`/`quit` reach `finally: hud.stop()`; fatal errors keep their non-zero exit status. |

## Development checks

After running `setup.ps1`, install the development-only tooling and run the full local check:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\check.ps1
```

`requirements-dev.txt` contains only `ruff>=0.6`. `check.ps1` uses `.venv\Scripts\python.exe` and exits if
the venv or Ruff is missing; otherwise it runs the same three checks as CI:

1. `python -m py_compile jarvis.py hud.py doctor.py`
2. `python -m ruff check .`
3. `python -m unittest discover -s tests -v`

Ruff is configured in `pyproject.toml` for Python 3.12 with a 100-character line limit and a conservative
bug-focused rule set (`E4`, `E7`, `E9`, `F63`, `F7`, `F82`). The unit suite currently has **87 tests** in
three files:

- `tests/test_action_utils.py` — JSON extraction, plan normalisation (including padded action names),
  URL/username/keys/direction validation (including unsafe-character, malformed-host and invalid-port
  rejection), direct clock/date answers (including event/place deferral and apostrophe-less wording),
  protected-window matching, safe app-name checks, booleans and integer coercion, search/text input
  validation, and scroll/volume/wait payload bounds.
- `tests/test_doctor.py` — module lookup, `espeak-ng` discovery, HUD page checks and HUD port scanning.
- `tests/test_hud.py` — event fan-out, stats collection with partial failures, HUD window lifecycle,
  repeated start and server shutdown/socket cleanup.

Optional git hooks are defined in `.pre-commit-config.yaml`: after installing `pre-commit` separately and
running `pre-commit install`, commits run `python -m ruff check .` and
`python -m unittest discover -s tests -v`.

### Continuous integration and repository automation

`.github/workflows/ci.yml` runs on every push to `main` and on pull requests. On `ubuntu-latest` with
Python 3.12 it installs `requirements-dev.txt` and runs the same compile, Ruff and unit-test commands; it
does not install runtime dependencies or load models.

Dependabot checks the `pip` ecosystem and GitHub Actions weekly, with up to five open pull requests per
ecosystem (labelled `dependencies`, plus `github-actions` for Actions). `.github/` also contains the
pull-request template and the bug-report and feature-request issue templates.

## Configuration

Everything configurable lives at the top of `jarvis.py`:

| Setting | Default | Notes |
| --- | --- | --- |
| `WAKE_WORD` | `hey_jarvis` | openWakeWord model name |
| `WAKE_THRESHOLD` | `0.5` | Lower = more sensitive, higher = fewer false triggers |
| `WHISPER_MODEL` | `small` | `base` is faster, `small` handles accents better |
| `LLM_MODEL` | `Qwen/Qwen2.5-3B-Instruct` | Loaded in 4-bit on GPU |
| `FALLBACK_MODEL` | `Qwen/Qwen2.5-1.5B-Instruct` | Used automatically if the 4-bit load fails |
| `TTS_VOICE` | `bm_george` | British male; try `bm_lewis` or `am_adam` |
| `ALWAYS_LISTEN` | `True` | Keep listening until "go to sleep" |
| `FOLLOWUP_SECONDS` | `8` | Wait in seconds for speech to start; in one-shot mode (`ALWAYS_LISTEN = False`) the first try after the wake word uses 4 s instead |
| `INSTAGRAM_USER` | `""` | Your username, enables "my profile" and "saved posts" |
| `BROWSER` | `chrome` | `msedge` for Edge; used for searches and sites |
| `SAMPLE_RATE` | `16000` | Microphone sample rate in Hz |
| `CHUNK` | `1280` | Samples per audio frame (80 ms at 16 kHz, the size openWakeWord expects) |
| `SILENCE_SECONDS` | `1.2` | Quiet time that ends a recording |
| `MAX_RECORD_SECONDS` | `10` | Cap on the whole wait-for-speech and recording cycle |
| `SLEEP_PHRASES` | regex | Phrases that end continuous listening: "go to sleep", "stop listening", "standby"/"stand by" and "sleep mode" |

`LLM_MODEL` accepts other Hugging Face chat models; the source comments also list
`Qwen/Qwen3-4B-Instruct-2507` (about 2.8 GB VRAM), noting it is tight on a 4 GB card. Model and voice
changes take effect on the next launch.

### Window names

"Switch to …" and "close …" are matched against the window title, and the spoken name is first
translated through `WINDOW_ALIASES`:

| You say | Matches window |
| --- | --- |
| `chrome`, `browser`, `google chrome` | Chrome |
| `vs code`, `vscode`, `code` | Visual Studio Code |
| `explorer`, `file explorer` | File Explorer |
| `edge`, `firefox`, `spotify`, `notepad`, `word`, `excel`, `powerpoint`, `terminal`, `settings` | Same names |

Anything not in the alias table is matched as a partial/fuzzy substring of the real window title.

### Scroll speed

"Scroll down a little / normally / a lot" map to `SCROLL_CLICKS` and `SCROLL_DELAY`:

| Amount | Wheel notches | Delay between notches |
| --- | --- | --- |
| `small` | 3 | 0.25 s |
| `medium` | 8 | 0.12 s |
| `large` | 16 | 0.05 s |

"Keep scrolling" / auto-scroll runs the same notches on a background thread until `stop_scroll`, the next
command, or a 90-second safety cap. `amount` can also be a whole number of notches, clamped to 1–50; a
non-integer string falls back to 8 notches. `top` and `bottom` use `Ctrl+Home` / `Ctrl+End` for an instant
jump instead of repeating (continuous mode applies only to up/down/left/right). Before scrolling, the
pointer is moved to the centre of the active window if it is outside that window, since the mouse wheel
goes to whatever is under the pointer. Each notch is `WHEEL = 120` pyautogui units.

### Model loading

`load_llm()` prefers the big model on the GPU and degrades in two steps:

| Situation | What loads |
| --- | --- |
| CUDA available, 4-bit load succeeds | `Qwen2.5-3B-Instruct` in 4-bit NF4 (double quant, fp16 compute) on device 0 |
| CUDA available, 4-bit load throws | `Qwen2.5-1.5B-Instruct` in fp16 on the GPU, after `torch.cuda.empty_cache()` |
| No CUDA | `Qwen2.5-1.5B-Instruct` in fp32 on the CPU |

It prints the path it took (`LLM: … (4-bit, GPU)` or `LLM: … (CPU)`), and the fallback message includes the
exception, so a missing `bitsandbytes` is obvious from the console.

### Model stack, downloads and cache

| Stage | Default | Runs on |
| --- | --- | --- |
| Wake word | openWakeWord `hey_jarvis` (ONNX) | CPU |
| Speech-to-text | faster-whisper `small` (`int8`) | CPU |
| Planning | `Qwen/Qwen2.5-3B-Instruct` in 4-bit | GPU (CUDA) |
| Speech | Kokoro `bm_george` | CPU (24 kHz); `pyttsx3` fallback |

At import, Jarvis loads Qwen via `load_llm()` and initialises Kokoro (falling back to `pyttsx3`); the first
voice-mode run also calls `load_ears()`, which downloads the openWakeWord models and loads Whisper on CPU.
Later launches reuse the cached files. Whisper, Qwen and Kokoro use the Hugging Face cache
(`%USERPROFILE%\.cache\huggingface\hub` by default on Windows); set `HF_HOME` before launching to move it,
or delete a model directory to force a fresh download. openWakeWord downloads its feature, VAD and bundled
wake-word models (including `hey_jarvis`) through `openwakeword.utils.download_models()` into the installed
package's `resources/models` directory.

Rough VRAM guidance:

| GPU memory | Suggested setup |
| --- | --- |
| 4 GB (tested: RTX 3050) | Default 3B 4-bit; keep Whisper and wake word on CPU. |
| 6–8 GB | Default configuration with more headroom. |
| 2 GB | Set `LLM_MODEL` to `Qwen/Qwen2.5-1.5B-Instruct` and close other GPU apps. |
| No NVIDIA GPU | CUDA is unavailable, so the loader uses the 1.5B fallback in fp32 on CPU; replies are slower. |

Model and voice constants are read at import time; restart Jarvis after changing `WHISPER_MODEL`,
`LLM_MODEL`, `FALLBACK_MODEL`, `TTS_VOICE` or `WAKE_WORD`.

## HUD

The Stark-style window is plain HTML served by `hud.py` — no build step and no extra installs beyond optional
`psutil`:

- `hud.start()` binds `127.0.0.1` on the first free port in **8765–8775**, starts a daemon HTTP server, and
  opens it in Edge app mode, fullscreen (`msedge --app=<url> --start-fullscreen`); if Edge cannot be launched
  it falls back to the default browser. `hud.start(fullscreen=False)` opens a windowed app instead.
- If no port is free, `start()` prints `HUD: no free port` and returns `None`; Jarvis keeps running without
  the HUD.
- `hud.stop()` terminates the Edge window process, then shuts the HTTP server down and closes its listening
  socket (`server_close()`), so repeated start/stop cycles release the bound port. Cleanup errors are swallowed
  and the server reference is cleared even if shutdown fails.
- `/show` and `/hide` toggle the window; `python jarvis.py --no-hud` skips the HUD server and window entirely.
- `psutil` powers only the stats panel (the page polls `/stats` every 2 seconds) — everything else works
  without it.

| Endpoint | Response |
| --- | --- |
| `/` and any unknown path | `hud.html` as `text/html; charset=utf-8`. |
| `/events` | Server-Sent Events stream (`text/event-stream`), with a `: ping` comment every 15 seconds. |
| `/show`, `/hide` | Opens/closes the HUD window and returns `{"ok":true}`. |
| `/stats` | JSON with `cpu` and `ram` percentages, plus `bat` when a battery is present; individual sensor failures are omitted and without `psutil` it returns `{}`. |

`/events` sends `data: {...}` frames with a `type`:

| `type` | Fields | Meaning |
| --- | --- | --- |
| `state` | `v` | `idle`, `listening`, `thinking`, `speaking` or `error`. |
| `level` | `v` (rounded to 3 decimals), optional `bands` | Voice/playback meter in the 0–1 range. |
| `user` | `text` | Transcript of the typed or spoken command. |
| `jarvis` | `text` | Reply being spoken. |
| `action` | `name`, `arg` | Action dispatch; `arg` is the first non-`action` field value as a string. |

## Safety and privacy

- **Fixed action whitelist** — the LLM can only pick from `ACTIONS`; there is no arbitrary shell execution.
- **Protected windows** — `close_window` refuses anything matching `PROTECTED_TITLES` after ignoring case, punctuation and spacing (PowerShell, Command Prompt, Windows Terminal, VS Code, Jarvis/J.A.R.V.I.S).
- **Elevated shell is explicit** — `open_command_prompt_admin` goes through the normal Windows UAC prompt, so it is always visible.
- **Panic switch** — `pyautogui.FAILSAFE` is on: slam the mouse into a screen corner to abort automated input.
- **Stays on the machine** — wake word, STT, the LLM and TTS all run locally; nothing is sent to a cloud API.

### Window closing

`close_window` resolves the spoken name (or uses the active window when no name is given), then:

- No matching window, or a window with no title → "I don't see a window to close."
- Title contains any entry from `PROTECTED_TITLES` — `powershell`, `command prompt`, `windows terminal`,
  `visual studio code`, `jarvis` → "I won't close that one, it's protected."
- Anything else → `w.close()`, a *polite* close: the app still gets to ask about unsaved work.

`is_protected_title()` lowercases the title, drops every non-alphanumeric character and then performs the
substring test, so `J.A.R.V.I.S`, `J A R V I S`, `Power Shell` and `Visual Studio Code - main.py` are
protected while "Notepad" is not.

## Adding a new ability

1. Write a Python function that takes the action dict.
2. Add it to the `ACTIONS` dictionary.
3. Add its signature and an example to the `SYSTEM` prompt.

## Troubleshooting

For a quick, read-only environment check, run:

```powershell
python doctor.py
```

It loads no models and prints `[ OK ]`, `[WARN]` or `[FAIL]` lines for Python 3.12+, `hud.html`, the core
packages, recommended packages (`bitsandbytes`, `pyttsx3`, `psutil`, `PySide6`), `espeak-ng` (on `PATH` or
in the default install locations), CUDA/GPU memory and free HUD ports in 8765–8775. It exits `1` when a
required item fails (including Python or `hud.html`) and `0` otherwise, even if optional pieces produce
warnings.

| Symptom | Fix |
| --- | --- |
| Wake word never fires, or fires too often | Tune `WAKE_THRESHOLD` (default `0.5` — lower is more sensitive, higher gives fewer false triggers) |
| "4-bit load ... failed" on startup | `bitsandbytes` is missing or the GPU can't fit the model — `pip install -U bitsandbytes`. Otherwise it continues on `Qwen2.5-1.5B-Instruct` automatically |
| No speech output / espeak-ng error | Install [espeak-ng](https://github.com/espeak-ng/espeak-ng/releases) (Windows `.msi`); `pyttsx3` is the optional fallback voice |
| Microphone hears nothing | Allow microphone access for the terminal in Windows privacy settings and make the right input device the default. Run `python jarvis.py --text` to test the rest of the pipeline |
| It keeps responding after a command | By design when `ALWAYS_LISTEN` is on — say "go to sleep" to stop |
| HUD doesn't open | Check the port printed at startup; `hud.py` picks the first free port on `127.0.0.1` |
| Model download is slow | First run only; Hugging Face models are cached on disk (see [Models, downloads and cache](#model-stack-downloads-and-cache)) |
| "Go to my Instagram profile / saved posts" does nothing | Those two need `INSTAGRAM_USER` set; otherwise it says "Set your Instagram username in the config first." |
| An app name isn't recognised | Add an alias to the `APPS` dict at the top of `jarvis.py` (e.g. `"notepad": "notepad"`), then restart |
| Opening a site says "That doesn't look like a web address." | The URL was blank, contained whitespace, quotes, a backslash or a control character, used a non-`http(s)` scheme, or had a malformed host or port; retry with a plain web address |

## Documentation

Deeper guides live in [`docs/`](docs/README.md): configuration, command line, models, HUD,
architecture, the full action reference, troubleshooting and the contribution workflow.

## Notes

- Tested on an RTX 3050 (4 GB VRAM). Whisper and the wake word run on CPU (int8) so the LLM fits on the GPU.
- If VRAM is tight, switch `LLM_MODEL` to the 1.5B model or close other GPU apps.
- `hud.html.bak` is a local backup and is ignored by git.
