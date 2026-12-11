"""Scripted adapter: replays a list of assistant messages. For tests and model-less smoke runs."""

from __future__ import annotations

import json
import re
from typing import Any


def tool_call(name: str, args: dict, i: int = 0) -> dict:
    return {
        "id": f"call_{i}",
        "type": "function",
        "function": {"name": name, "arguments": json.dumps(args)},
    }


def final_text(status="answered", value="1/3", typ="rational", text="", **kw) -> str:
    block = {
        "status": status,
        "answer": {"type": typ, "value": value} if status == "answered" else None,
        "assumptions": kw.get("assumptions", []),
        "clarify_question": kw.get("clarify_question"),
        "sources": kw.get("sources", []),
    }
    return f"{text}\n```json\n{json.dumps({'alea_final': block}, ensure_ascii=False)}\n```"


class MockAdapter:
    def __init__(self, cfg: dict[str, Any], script: list[dict] | None = None):
        self.cfg = cfg
        self.script = list(script or [])
        self.seen: list[list[dict]] = []

    def chat(self, messages: list[dict], tools: list[dict] | None, on_text=None) -> dict[str, Any]:
        self.seen.append([dict(m) for m in messages])
        if self.script:
            msg = self.script.pop(0)
        else:  # default: abstain, so a model-less smoke run is honest about not answering
            msg = {"content": final_text("abstain", text="(mock model: no answer)")}
        msg = {
            "role": "assistant",
            "content": msg.get("content", ""),
            **({"tool_calls": msg["tool_calls"]} if msg.get("tool_calls") else {}),
        }
        if on_text and msg["content"]:  # "streams" word by word, like a real model
            for piece in re.findall(r"\S+\s*|\s+", msg["content"]):
                on_text(piece)
        n = sum(len(str(m.get("content", ""))) for m in messages) // 4
        return {
            "message": msg,
            "usage": {"prompt": n, "completion": len(msg["content"]) // 4},
            "seconds": 0.0,
            "finish_reason": "stop",
        }
