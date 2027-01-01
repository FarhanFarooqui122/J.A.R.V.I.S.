"""Pure helpers for validating model output and action payloads."""
from __future__ import annotations

import datetime
import json
import math
import re
from collections.abc import Iterable
from typing import Any
from urllib.parse import urlsplit

INSTAGRAM_USERNAME = re.compile(r"^[A-Za-z0-9._]{1,30}$")
APP_NAME_PATTERN = re.compile(r"^[A-Za-z0-9 ._+-]+$")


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


def normalize_volume_steps(value: Any, default: int = 5) -> int:
    """Return volume key presses, clamped to 1-50 after rejecting invalid payloads."""
    steps = coerce_int(value)
    if steps is None:
        steps = default
    return max(1, min(steps, 50))


def normalize_wait_seconds(value: Any, default: float = 1.0, maximum: float = 10.0) -> float:
    """Return a finite wait duration clamped to 0..maximum, or the default when invalid."""
    if isinstance(value, bool) or value is None:
        return default
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(seconds):
        return default
    return max(0.0, min(seconds, maximum))


def normalize_instagram_user(value: Any) -> str:
    """Return a valid Instagram username, or an empty string when the value is unusable."""
    if not isinstance(value, str):
        return ""
    username = value.strip().lstrip("@").replace(" ", "")
    return username if INSTAGRAM_USERNAME.fullmatch(username) else ""


def normalize_search_query(value: Any) -> str:
    """Return a stripped search query, or an empty string when it is unusable."""
    return value.strip() if isinstance(value, str) else ""


def normalize_text_input(value: Any, *, strip: bool = False) -> str:
    """Return a string text payload, treating missing and non-string values as empty."""
    if not isinstance(value, str):
        return ""
    return value.strip() if strip else value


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
        port = parts.port
    except ValueError:
        return ""
    if (
        parts.scheme.lower() not in {"http", "https"}
        or not parts.netloc
        or not hostname
        or port == 0
    ):
        return ""
    return url


def normalize_scroll_direction(value: Any) -> str | None:
    """Return a supported scroll direction, defaulting to ``down`` when absent."""
    if value is None:
        return "down"
    direction = str(value).strip().lower()
    return direction if direction in SCROLL_DIRECTIONS else None


def normalize_scroll_amount(
    value: Any,
    presets: dict[str, int],
    delays: dict[str, float],
) -> tuple[int, float]:
    """Return wheel notches and repeat delay for a preset or numeric scroll amount."""
    key = "medium" if value is None else str(value).strip().lower()
    if key in presets:
        return presets[key], delays.get(key, 0.12)
    clicks = coerce_int(key)
    if clicks is None:
        clicks = presets.get("medium", 8)
    return max(1, min(clicks, 50)), 0.12


def as_bool(value: Any) -> bool:
    """Interpret JSON booleans plus common string/number truthy values."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        if isinstance(value, float) and math.isnan(value):
            return False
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
        text = value.strip()
        if not re.fullmatch(r"[+-]?[0-9]+", text):
            return None
        return int(text)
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


def is_safe_app_name(value: Any) -> bool:
    """Return True when a raw app name is plain words without shell characters or paths."""
    return isinstance(value, str) and bool(APP_NAME_PATTERN.fullmatch(value.strip()))


def _compact_title(value: str) -> str:
    return "".join(char for char in value.lower() if char.isalnum())


TYPING_PROTECTED_TITLES = ("powershell", "command prompt", "jarvis")


def should_refuse_typing(title: Any) -> bool:
    """Return True when the active window title should never receive synthetic typing."""
    return is_protected_title(title, TYPING_PROTECTED_TITLES)


def is_protected_title(title: Any, protected_titles: Iterable[str]) -> bool:
    """Match protected window titles ignoring case, punctuation and spacing."""
    if not isinstance(title, str):
        return False
    compact_title = _compact_title(title)
    if not compact_title:
        return False
    for term in protected_titles:
        if not isinstance(term, str):
            continue
        compact_term = _compact_title(term)
        if compact_term and compact_term in compact_title:
            return True
    return False


_ASK_PHRASE = r"(?:(?:can|could|would)\s+you\s+)?(?:tell|give|say)\s+(?:me\s+)?"
_TIME_PHRASE = r"(?:the\s+)?(?:current\s+)?time"
_DATE_PHRASE = r"(?:the\s+)?(?:current\s+|today's\s+)?date"
_DAY_PHRASE = r"(?:the\s+)?(?:current\s+)?day(?:\s+of\s+the\s+week)?"

_TIME_QUERY = re.compile(
    rf"(?:what(?:'s|\s+is)?\s+{_TIME_PHRASE}(?:\s+is\s+it)?(?:\s+right\s+now|\s+now)?"
    rf"|{_ASK_PHRASE}{_TIME_PHRASE}(?:\s+right\s+now|\s+now)?"
    rf"|do\s+you\s+know\s+{_TIME_PHRASE}"
    rf"|(?:current\s+)?time(?:\s+right\s+now|\s+now)?)"
)
_DATE_QUERY = re.compile(
    rf"(?:what(?:'s|\s+is)?\s+{_DATE_PHRASE}(?:\s+is\s+it)?(?:\s+today)?(?:\s+right\s+now|\s+now)?"
    rf"|what(?:'s|\s+is)?\s+{_DAY_PHRASE}(?:\s+is\s+(?:it|today))?(?:\s+today)?(?:\s+right\s+now|\s+now)?"
    rf"|what\s+day\s+are\s+we(?:\s+on)?"
    rf"|what(?:'s|\s+is)\s+today"
    rf"|{_ASK_PHRASE}{_DATE_PHRASE}(?:\s+today)?"
    rf"|{_ASK_PHRASE}{_DAY_PHRASE}(?:\s+today)?"
    rf"|(?:today's|current)\s+date"
    rf"|(?:the\s+)?(?:today's\s+|current\s+)?date(?:\s+today)?"
    rf"|(?:the\s+)?day(?:\s+of\s+the\s+week)?(?:\s+today)?)"
)
_COMBINED_PHRASE = (
    rf"(?:{_DATE_PHRASE}\s+and\s+{_TIME_PHRASE}|{_TIME_PHRASE}\s+and\s+{_DATE_PHRASE})"
)
_COMBINED_QUERY = re.compile(
    rf"(?:what(?:'s|\s+is)?\s+|{_ASK_PHRASE})?{_COMBINED_PHRASE}"
    rf"(?:\s+is\s+it)?(?:\s+today)?(?:\s+right\s+now|\s+now)?"
)


def _normalize_question(text: str) -> str:
    normalized = " ".join(text.lower().replace("’", "'").replace(",", " ").split())
    normalized = re.sub(r"\bwhats\b", "what's", normalized)
    normalized = re.sub(r"\btodays\b", "today's", normalized)
    normalized = normalized.strip(" .?!")
    while True:
        stripped = re.sub(r"^(?:hey\s+jarvis|please)\b\s*", "", normalized)
        if stripped == normalized:
            break
        normalized = stripped
    return re.sub(r"\s+\bplease$", "", normalized).strip()


def quick_answer(text: str, now: datetime.datetime | None = None) -> str | None:
    """Answer direct clock/calendar questions locally; defer everything else to the LLM."""
    if not isinstance(text, str):
        return None
    question = _normalize_question(text)
    if not question:
        return None
    both = bool(_COMBINED_QUERY.fullmatch(question))
    asks_time = both or bool(_TIME_QUERY.fullmatch(question))
    asks_date = both or bool(_DATE_QUERY.fullmatch(question))
    if not (asks_time or asks_date):
        return None
    now = now or datetime.datetime.now()
    clock = now.strftime("%I:%M %p").lstrip("0")
    day = f"{now.strftime('%A')}, {now.day} {now.strftime('%B %Y')}"
    if asks_time and asks_date:
        return f"It's {clock} on {day}."
    if asks_time:
        return f"It's {clock}."
    return f"Today is {day}."
