"""Tony-Stark-style HUD for Jarvis. Serves hud.html and streams live events to it (no extra installs)."""
import json
import queue
import subprocess
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    import psutil          # optional: pip install psutil (CPU/RAM panel)
except ImportError:
    psutil = None
else:
    # cpu_percent() is relative to the previous call; prime it so the first
    # /stats poll shows a real value instead of 0.0.
    try:
        psutil.cpu_percent(None)
    except Exception:
        pass

PAGE = Path(__file__).with_name("hud.html")
_clients, _lock = [], threading.Lock()
_hud_proc = None          # subprocess.Popen for the Edge/HUD window
_hud_port = None          # port the HUD server is listening on
_hud_visible = False      # whether the HUD window is currently open
_hud_srv = None           # ThreadingHTTPServer instance


def emit(kind, **data):
    with _lock:
        clients = list(_clients)
    if not clients:
        return
    msg = "data: " + json.dumps({"type": kind, **data}) + "\n\n"
    for q in clients:
        q.put(msg)


def state(s):
    emit("state", v=s)  # idle | listening | thinking | speaking | error


def level(v):
    emit("level", v=round(float(v), 3))


def _stats():
    """Collect the HUD stats that are currently readable, tolerating partial failures."""
    if not psutil:
        return {}

    stats = {}
    try:
        stats["cpu"] = psutil.cpu_percent()
    except Exception:
        pass
    try:
        stats["ram"] = psutil.virtual_memory().percent
    except Exception:
        pass
    try:
        battery = psutil.sensors_battery()
    except Exception:
        battery = None
    if battery:
        stats["bat"] = battery.percent
    return stats


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, ctype):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/show"):
            _show_hud()
            self._send(b'{"ok":true}', "application/json")
        elif self.path.startswith("/hide"):
            _hide_hud()
            self._send(b'{"ok":true}', "application/json")
        elif self.path.startswith("/events"):
            q = queue.Queue()
            with _lock:
                _clients.append(q)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            try:
                while True:
                    try:
                        m = q.get(timeout=15)
                    except queue.Empty:
                        m = ": ping\n\n"
                    self.wfile.write(m.encode())
                    self.wfile.flush()
            except Exception:
                pass
            finally:
                with _lock:
                    _clients.remove(q)
        elif self.path.startswith("/stats"):
            self._send(json.dumps(_stats()).encode(), "application/json")
        else:
            self._send(PAGE.read_bytes(), "text/html; charset=utf-8")


def _show_hud(fullscreen=True):
    global _hud_proc, _hud_visible
    if _hud_visible:
        return
    url = f"http://127.0.0.1:{_hud_port}"
    flags = " --start-fullscreen" if fullscreen else ""
    try:
        _hud_proc = subprocess.Popen(
            f'start "" msedge --app={url}{flags}', shell=True
        )
    except Exception:
        webbrowser.open(url)
    _hud_visible = True
    print("HUD shown:", url)


def _hide_hud():
    global _hud_proc, _hud_visible
    if not _hud_visible:
        return
    if _hud_proc is not None:
        try:
            _hud_proc.terminate()
        except Exception:
            pass
        _hud_proc = None
    _hud_visible = False
    print("HUD hidden")


def stop():
    """Terminate the HUD window and stop the HTTP server."""
    global _hud_srv
    _hide_hud()
    if _hud_srv is not None:
        srv = _hud_srv
        _hud_srv = None
        try:
            srv.shutdown()
        except Exception:
            pass
        try:
            srv.server_close()
        except Exception:
            pass


def start(fullscreen=True):
    global _hud_port, _hud_proc, _hud_visible, _hud_srv
    if _hud_srv is not None and _hud_port is not None:
        _show_hud(fullscreen)
        return _hud_srv, _hud_port
    for port in range(8765, 8776):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), _Handler)
            break
        except OSError:
            continue
    else:
        print("HUD: no free port")
        return None
    _hud_port = port
    _hud_srv = srv
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}"
    _show_hud(fullscreen)
    print("HUD:", url)
    return srv, port
