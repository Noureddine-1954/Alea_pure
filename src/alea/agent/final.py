"""Find and validate the closing {"alea_final": ...} block of an answer."""

from __future__ import annotations

import json
import re
from typing import Any

STATUSES = {"answered", "clarify", "abstain"}
TYPES = {"rational", "real", "integer", "set", "interval", "expression", "distribution", "text"}


def parse_final(text: str | None) -> tuple[dict[str, Any] | None, str | None]:
    """Return (block, None) or (None, reason). Uses the last decodable block in the text."""
    if not text:
        return None, "empty answer"
    dec = json.JSONDecoder()
    found = None
    for m in re.finditer(r'\{\s*"alea_final"', text):
        try:
            obj, _ = dec.raw_decode(text, m.start())
            found = obj["alea_final"]
        except (json.JSONDecodeError, KeyError):
            continue
    if found is None:
        return None, "no parsable alea_final block"
    if not isinstance(found, dict):
        return None, "alea_final must be an object"
    if found.get("status") not in STATUSES:
        return None, f"status must be one of {sorted(STATUSES)}"
    if found["status"] == "answered":
        ans = found.get("answer")
        if not isinstance(ans, dict) or ans.get("type") not in TYPES or "value" not in ans:
            return None, "answered needs answer {type, value} with a known type"
    if found["status"] == "clarify" and not found.get("clarify_question"):
        return None, "clarify needs a clarify_question"
    found.setdefault("assumptions", [])
    found.setdefault("sources", [])
    return found, None
