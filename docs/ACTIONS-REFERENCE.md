# Action reference

This is the complete catalogue of the 48 capabilities the language model may request. Every name
below is a key in the `ACTIONS` dictionary in `jarvis.py`; anything else is rejected by the
dispatcher. The reserved `exit` action is handled directly by `run_command()` and is therefore not
in the dictionary.

The model is told about these in the `SYSTEM` prompt, so the payloads here mirror that prompt.

## Apps, search and folders

| Action | Payload | Handler |
| --- | --- | --- |
| `open_app` | `{"name": "<app name>"}` | `open_app` |
| `open_website` | `{"url": "<url>"}` | `open_website` |
| `google_search` | `{"query": "<text>"}` | `google_search` |
| `youtube_search` | `{"query": "<text>"}` | `youtube_search` |
| `open_folder` | `{"path": "downloads\|documents\|desktop\|pictures\|music\|videos\|<full path>"}` | `open_folder` |

`open_app` resolves the spoken name through `APPS`, so aliases such as `"vs code"` or `"notepad"`
work. If fuzzy matching also misses, the raw name is launched only when it contains plain letters,
digits, spaces, `.`, `_`, `+` or `-`. `open_folder` accepts the named folders or any absolute path.

## Keyboard, mouse and text

| Action | Payload | Handler |
| --- | --- | --- |
| `type_text` | `{"text": "<text>", "search_box": <optional bool>, "enter": <optional bool>}` | `type_text` |
| `press_keys` | `{"keys": ["ctrl", "t"]}` | `press_keys` |
| `screenshot` | none | `screenshot` |
| `scroll` | `{"direction": "up\|down\|left\|right\|top\|bottom", "amount": "small\|medium\|large", "continuous": <optional bool>}` | `scroll` |
| `stop_scroll` | none | `stop_scroll` |

`type_text` with `search_box` focuses the site's search box first; `enter` presses Enter after
typing. `scroll` with `continuous: true` repeats until `stop_scroll` (or the scroll timeout).

## Clipboard and editing

| Action | Payload | Handler |
| --- | --- | --- |
| `clipboard_copy` | none | `clipboard_copy` |
| `clipboard_paste` | none | `clipboard_paste` |
| `clipboard_cut` | none | `clipboard_cut` |
| `select_all` | none | `select_all` |
| `undo` | none | `undo` |
| `redo` | none | `redo` |

These send the normal Windows shortcuts to the focused window.

## Audio and media

| Action | Payload | Handler |
| --- | --- | --- |
| `volume` | `{"direction": "up\|down\|mute"}` | `volume` |
| `media` | `{"key": "playpause\|nexttrack\|prevtrack"}` | `media` |

## System and power

| Action | Payload | Handler | Notes |
| --- | --- | --- | --- |
| `system_power` | `{"mode": "shutdown\|restart\|sleep\|hibernate\|cancel"}` | `system_power` | `cancel` aborts a pending shutdown. |
| `lock_screen` | none | `lock_screen` | Locks the workstation. |
| `empty_recycle_bin` | none | `empty_recycle_bin` | Destructive; only on an explicit request. |
| `system_info` | none | `system_info` | Prints CPU/OS information. |
| `ip_address` | none | `ip_address` | Answers with the local IP. |
| `wait` | `{"seconds": 2}` | `wait` | Pause between dependent actions. |
| `exit` | none | *(reserved)* | `run_command()` returns `False`; not in `ACTIONS`. |

## Windows

| Action | Payload | Handler | Notes |
| --- | --- | --- | --- |
| `switch_window` | `{"name": "<part of title>"}` | `switch_window` | Also resolves `WINDOW_ALIASES`. |
| `close_window` | `{"name": "<optional>"}` | `close_window` | Refuses `PROTECTED_TITLES`; no name closes the active window. |
| `minimize_all` | none | `minimize_all` | Shows the desktop. |
| `restore_all` | none | `restore_all` | Restores minimised windows. |
| `window_maximize` | none | `window_maximize` | Maximises the active window. |
| `window_restore` | none | `window_restore` | Restores the active window. |
| `window_snap` | `{"side": "left\|right"}` | `window_snap` | Snaps the active window. |
| `show_desktop` | none | `show_desktop` | Same effect as `minimize_all`. |
| `toggle_fullscreen` | none | `toggle_fullscreen` | Sends F11. |
| `task_view` | none | `task_view` | Opens Task View. |
| `action_center` | none | `action_center` | Opens the notification centre. |

## Settings and tools

| Action | Payload | Handler |
| --- | --- | --- |
| `open_settings_page` | `{"page": "network\|wifi\|sound\|display\|apps\|privacy\|accounts\|time\|update\|bluetooth\|personalization"}` | `open_settings_page` |
| `open_control_panel` | none | `open_control_panel` |
| `open_device_manager` | none | `open_device_manager` |
| `open_task_manager` | none | `open_task_manager` |
| `open_command_prompt_admin` | none | `open_command_prompt_admin` |

The elevated prompt is intentional: Windows shows its normal UAC confirmation, so elevation is
always visible to the user.

## Browser and Instagram

| Action | Payload | Handler |
| --- | --- | --- |
| `close_tab` | `{"name": "<optional title part>", "number": <optional 1-8>}` | `close_tab` |
| `switch_tab` | `{"name": "<optional title part>", "number": <optional 1-9>, "direction": "next\|previous"}` | `switch_tab` |
| `reopen_tab` | none | `reopen_tab` |
| `new_tab` | none | `new_tab` |
| `browser_action` | `{"cmd": "refresh\|back\|forward\|zoom in\|zoom out\|zoom reset\|bookmark\|history\|downloads\|incognito"}` | `browser_action` |
| `browser_type` | `{"target": "chrome\|youtube\|yt", "text": "<text>"}` | `browser_type` |
| `instagram` | `{"section": "home\|messages\|explore\|reels\|notifications\|profile\|saved", "user": "<optional username>"}` | `instagram` |
| `reel` | `{"direction": "next\|previous"}` | `reel` |

`instagram` needs `INSTAGRAM_USER` for the `profile` and `saved` sections. Use the tab actions when
the user says "tab"; use `close_window` only for a whole app window.

## Dispatch rules

`run_command()` processes `actions` in order:

1. `exit` stops the loop without consulting `ACTIONS`.
2. Unknown names print `Unknown action: <name>` and are skipped.
3. Each handler receives the complete action dictionary.
4. An exception in one handler is printed and the remaining actions still run.
5. The HUD receives an `action` event for every dispatched name.

## Related pages

- [Adding an action](ADDING-ACTIONS.md) — how to add a new entry safely.
- [Configuration](CONFIGURATION.md) — `APPS`, `WINDOW_ALIASES` and `PROTECTED_TITLES`.
- [Voice pipeline](VOICE-PIPELINE.md) — how the JSON plan is produced.
