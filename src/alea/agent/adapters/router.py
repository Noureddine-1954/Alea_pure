"""Router (M11): a small model for chat and explanations, a strong model for solving.

Evaluated as an extra configuration, outside the four-setting comparison.
"""

from __future__ import annotations

import re
from typing import Any

EXPLAIN = re.compile(
    r"\b(explique|expliquer|pourquoi|c'est quoi|qu'est-ce|définition|definition|explain|why|what is|difference|différence)\b",
    re.I,
)
NUMBER = re.compile(r"\d")


def route(message: str) -> str:
    """'chat' for explanations without data, 'solve' for anything with numbers to compute."""
    return "chat" if EXPLAIN.search(message) and len(NUMBER.findall(message)) <= 1 else "solve"


class RouterAdapter:
    """Sends a conversation to cfg['chat_model'] or cfg['solve_model'] based on the last user message."""

    def __init__(self, cfg: dict[str, Any], make=None):
        from alea.agent.config import model_config
        from alea.agent.loop import make_adapter

        make = make or (lambda name: make_adapter(model_config(name)))
        self.cfg = cfg
        self.small, self.big = make(cfg["chat_model"]), make(cfg["solve_model"])
        self.last_route: str | None = None

    def chat(self, messages: list[dict], tools: list[dict] | None, on_text=None) -> dict[str, Any]:
        if (
            messages[-1]["role"] == "user" or self.last_route is None
        ):  # new question; tool turns keep the route
            user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
            self.last_route = route(user)
        kw = {"on_text": on_text} if on_text else {}
        return (self.small if self.last_route == "chat" else self.big).chat(messages, tools, **kw)
