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
