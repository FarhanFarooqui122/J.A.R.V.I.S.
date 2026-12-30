# Configuration

J.A.R.V.I.S has no config file and reads no environment variables. Every setting is a Python
constant near the top of `jarvis.py`. Change the value, restart the assistant, and the new
behaviour applies.

## Core settings

| Constant | Default | Purpose |
| --- | --- | --- |
| `WAKE_WORD` | `hey_jarvis` | openWakeWord model name. |
| `WAKE_THRESHOLD` | `0.5` | Wake score needed to trigger. Lower = more sensitive. |
| `WHISPER_MODEL` | `small` | Speech-to-text size. `base` is faster; `small` handles accents better. |
| `LLM_MODEL` | `Qwen/Qwen2.5-3B-Instruct` | Main model, loaded in 4-bit on the GPU. |
| `FALLBACK_MODEL` | `Qwen/Qwen2.5-1.5B-Instruct` | Used automatically when the 4-bit load fails. |
| `TTS_VOICE` | `bm_george` | Kokoro voice. Try `bm_lewis` or `am_adam`. |
| `ALWAYS_LISTEN` | `True` | Keep taking commands until a sleep phrase. |
| `FOLLOWUP_SECONDS` | `8` | Follow-up window when `ALWAYS_LISTEN` is `False`. |
| `INSTAGRAM_USER` | `""` | Enables "my profile" and "saved posts" when set. |
| `BROWSER` | `chrome` | Browser used for searches and sites (`msedge` for Edge). |

Timing constants (`CHUNK`, `SILENCE_SECONDS`, `MAX_RECORD_SECONDS`) and the sleep phrases are
described in [Voice pipeline](VOICE-PIPELINE.md).

## App aliases

`APPS` maps a spoken name to something Windows can launch. Add an entry when an app is not
recognised:

```python
APPS = {
    # ...
    "notepad": "notepad",
    "my editor": r"C:\Tools\editor.exe",
}
```

Keep the key lowercase; matching is done on the normalised transcript.

## Window aliases

`WINDOW_ALIASES` maps spoken names to a substring of the real window title for `switch_window`
and `close_window`:

```python
WINDOW_ALIASES = {
    # ...
    "browser": "chrome",
    "vs code": "visual studio code",
}
```

Matching is a case-insensitive substring test, so short, distinctive fragments work best.

## Scroll speed

`SCROLL_CLICKS` and `SCROLL_DELAY` control continuous auto-scroll:

| Preset | Clicks per step | Delay between steps |
| --- | --- | --- |
| `small` | 3 | 0.25 s |
| `medium` | 8 | 0.12 s |
| `large` | 16 | 0.05 s |

Change the dictionaries to add a preset; the spoken name is the key.

## Protected windows

`PROTECTED_TITLES` lists window-title terms. `close_window` refuses to close any window whose
title matches one of them after lowercasing and dropping punctuation and spaces:

```python
PROTECTED_TITLES = ["powershell", "command prompt", "windows terminal", "visual studio code", "jarvis"]
```

Add your own entries for anything that should never be closed by voice. Because `is_protected_title()`
compacts titles to letters and digits before the substring test, `J.A.R.V.I.S`, `Power Shell` and
`Visual Studio Code - main.py` are protected while `Notepad` is not.

## Where to change what

| I want to... | Edit |
| --- | --- |
| Make the wake word easier to trigger | `WAKE_THRESHOLD` |
| Use a smaller/faster model | `LLM_MODEL` or `WHISPER_MODEL` |
| Change the voice | `TTS_VOICE` |
| Stop it listening after one command | `ALWAYS_LISTEN = False` |
| Add an app or window alias | `APPS` / `WINDOW_ALIASES` |
| Protect another window from closing | `PROTECTED_TITLES` |
| Add or change an ability | see [Adding an action](ADDING-ACTIONS.md) |

## Verifying a change

```powershell
python -m py_compile jarvis.py hud.py
.\run.ps1 --text
```

`--text` avoids the microphone, so configuration mistakes in planning, dispatch or speech show
up immediately.
