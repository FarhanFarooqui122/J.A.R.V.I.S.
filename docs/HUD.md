# HUD

The HUD is a plain HTML page (`hud.html`) served by `hud.py` from a loopback-only HTTP server.
There is no build step and no framework: Python's standard library does the serving, and `psutil`
is optional.

## Lifecycle

`hud.start()`:

1. Tries `127.0.0.1` on each port from **8765 to 8775** and keeps the first free one.
2. Starts a daemon `ThreadingHTTPServer` for that port.
3. Opens the page in Edge app mode, fullscreen (`msedge --app=<url> --start-fullscreen`) by
   default. `hud.start(fullscreen=False)` opens a normal app window instead. Falls back to the
   default browser if Edge cannot be launched.

`hud.stop()` closes the HUD window and shuts the server down.

If no port is free, `start()` prints `HUD: no free port` and returns `None`; the assistant keeps
working without the HUD.

## Endpoints

| Path | Response |
| --- | --- |
| `/` (and any unknown path) | `hud.html` as `text/html`. |
| `/show` | Opens the HUD window, returns `{"ok": true}`. |
| `/hide` | Closes the HUD window, returns `{"ok": true}`. |
| `/events` | Server-Sent Events stream (`text/event-stream`). |
| `/stats` | JSON with `cpu` and `ram` percentages, plus `bat` when a battery is present. Empty object without `psutil`. |

All endpoints are bound to `127.0.0.1`; the server is not reachable from other machines.

## Event stream

`/events` keeps the connection open and writes `data: <json>` frames. A `: ping` comment is sent
every 15 seconds so idle connections stay alive. Each JSON object has a `type`:

| `type` | Fields | Meaning |
| --- | --- | --- |
| `state` | `v` | One of `idle`, `listening`, `thinking`, `speaking`, `error`. |
| `level` | `v` (0–1) and optionally `bands` | Microphone or playback level for the meter. |
| `user` | `text` | The transcript of what you said. |
| `jarvis` | `text` | The line Jarvis is speaking. |
| `action` | `name`, `arg` | An action was dispatched; `arg` is the first non-`action` value. |

`jarvis.py` drives the stream through small helpers:

```python
hud.state("listening")
hud.level(0.42)
hud.emit("user", text=transcript)
hud.emit("action", name="open_app", arg="chrome")
```

The HUD needs no changes when a new action is added: `run_command()` emits the generic `action`
event for every dispatched name.

## CPU/RAM panel

The stats panel is the only part that depends on `psutil`:

```powershell
pip install psutil
```

Without it, `/stats` returns `{}` and the rest of the HUD still works. The page polls `/stats`
rather than pushing those numbers over the event stream.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| No HUD window | Read the `HUD: http://127.0.0.1:<port>` line printed at startup and open it manually. |
| Blank page | Confirm `hud.html` sits next to `hud.py`. |
| No live updates | Check the browser console for a failed `/events` request. |
| CPU/RAM panel empty | Install `psutil`. |
| Port already in use | The next free port in 8765–8775 is chosen automatically. |

## Security notes

The server has no authentication because it only listens on loopback. Do not change the bind
address or forward the port; doing so would expose the event stream and the `/show` and `/hide`
controls to your network.
