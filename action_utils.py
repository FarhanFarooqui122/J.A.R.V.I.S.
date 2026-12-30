"""Pure helpers for validating model output and action payloads."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlsplit

INSTAGRAM_USERNAME = re.compile(r"^[A-Za-z0-9._]{1,30}$")


def extract_json_object(text: Any) -> dict[str, Any] | None:
    """Return the first complete JSON object in *text*, ignoring prose around it."""
    if not isinstance(text, str):
        return None

    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(text[index:])
        except (json.JSONDecodeError, ValueError):
            continue
        if isinstance(value, dict):
            return value
    return None


SCROLL_DIRECTIONS = frozenset({"up", "down", "left", "right", "top", "bottom"})
VOLUME_DIRECTIONS = frozenset({"up", "down", "mute"})


def normalize_volume_direction(value: Any) -> str | None:
    """Return a supported volume direction, defaulting to ``up`` when absent."""
    if value is None:
        return "up"
    direction = str(value).strip().lower()
    return direction if direction in VOLUME_DIRECTIONS else None


def normalize_instagram_user(value: Any) -> str:
    """Return a valid Instagram username, or an empty string when the value is unusable."""
    if not isinstance(value, str):
        return ""
    username = value.strip().lstrip("@").replace(" ", "")
    return username if INSTAGRAM_USERNAME.fullmatch(username) else ""


def normalize_web_url(value: Any) -> str:
    """Return a usable http(s) URL, or an empty string when the value is not a web address."""
    if not isinstance(value, str):
        return ""
    url = value.strip()
    if not url or any(
        char.isspace() or ord(char) < 0x20 or ord(char) == 0x7F or char in {'"', "'", "\\"}
        for char in url
    ):
        return ""
    if "://" not in url:
        # Reject explicit schemes such as javascript:, mailto: and ftp:, but keep host:port.
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:\D", url):
            return ""
        url = "https://" + url
    try:
        parts = urlsplit(url)
        hostname = parts.hostname
        _ = parts.port
    except ValueError:
        return ""
    if parts.scheme.lower() not in {"http", "https"} or not parts.netloc or not hostname:
        return ""
    return url


def normalize_scroll_direction(value: Any) -> str | None:
    """Return a supported scroll direction, defaulting to ``down`` when absent."""
    if value is None:
        return "down"
    direction = str(value).strip().lower()
    return direction if direction in SCROLL_DIRECTIONS else None


def as_bool(value: Any) -> bool:
    """Interpret JSON booleans plus common string/number truthy values."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return False


def coerce_int(value: Any) -> int | None:
    """Return an integer for clean numeric payloads, otherwise ``None``."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else None
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            return None
    return None


def normalize_keys(value: Any) -> list[str]:
    """Return a safe key-combination list, accepting ``"ctrl+t"`` or ``["CTRL", "T"]``."""
    if isinstance(value, str):
        parts = value.replace("+", " ").split()
    elif isinstance(value, (list, tuple)):
        parts = [item for item in value if isinstance(item, str)]
    else:
        return []

    keys = [part.strip().lower() for part in parts if part.strip()]
    if not 1 <= len(keys) <= 4:
        return []
    return keys


def normalize_plan(payload: Any) -> dict[str, Any]:
    """Coerce a model response into a safe ``{"say": str, "actions": [dict]}`` plan."""
    if not isinstance(payload, dict):
        return {"say": "", "actions": []}

    say = payload.get("say", "")
    if not isinstance(say, str):
        say = ""

    raw_actions = payload.get("actions", [])
    if not isinstance(raw_actions, list):
        raw_actions = []

    actions = []
    for action in raw_actions:
        if not isinstance(action, dict):
            continue
        name = action.get("action")
        if isinstance(name, str) and name.strip():
            actions.append({**action, "action": name.strip()})

    return {"say": say.strip(), "actions": actions}
