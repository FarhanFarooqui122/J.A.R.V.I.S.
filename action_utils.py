"""Pure helpers for validating model output and action payloads."""
from __future__ import annotations

import json
from typing import Any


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
            actions.append(action)

    return {"say": say.strip(), "actions": actions}
