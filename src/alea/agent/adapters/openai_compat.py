"""OpenAI-compatible chat adapter: llama-server, Groq, OpenRouter (free tiers only)."""

from __future__ import annotations

import os
import threading
import time
from typing import Any

from openai import OpenAI


class OpenAICompat:
    def __init__(self, cfg: dict[str, Any], client: Any = None):
        self.cfg = cfg
        key = os.environ.get(cfg["api_key_env"], "") if cfg.get("api_key_env") else "none"
        if cfg.get("api_key_env") and not key:
            raise RuntimeError(f"{cfg['api_key_env']} is not set (see .env.example)")
        self.client = client or OpenAI(
            base_url=cfg["base_url"], api_key=key, timeout=cfg.get("timeout_s", 600)
        )
        self._last = 0.0
        self._lock = threading.Lock()  # throttle is shared by worker threads

    def chat(self, messages: list[dict], tools: list[dict] | None) -> dict[str, Any]:
        """One completion. Returns {message: dict, usage: {prompt, completion}, seconds}."""
        with self._lock:
            wait = self.cfg.get("throttle_s", 0) - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
        t = time.monotonic()
        kw: dict[str, Any] = {
            "model": self.cfg["model"],
            "messages": messages,
            "temperature": self.cfg.get("temperature", 0),
            "seed": self.cfg.get("seed", 0),
            "max_tokens": self.cfg.get("max_tokens", 2048),
        }
        if tools:
            kw["tools"] = tools
        if self.cfg.get("extra_body"):
            kw["extra_body"] = self.cfg["extra_body"]
        r = self.client.chat.completions.create(**kw)
        self._last = time.monotonic()
        msg = r.choices[0].message
        out: dict[str, Any] = {"role": "assistant", "content": msg.content or ""}
        if msg.tool_calls:
            out["tool_calls"] = [
                {
                    "id": c.id,
                    "type": "function",
                    "function": {"name": c.function.name, "arguments": c.function.arguments},
                }
                for c in msg.tool_calls
            ]
        u = r.usage
        return {
            "message": out,
            "usage": {
                "prompt": getattr(u, "prompt_tokens", 0),
                "completion": getattr(u, "completion_tokens", 0),
            },
            "seconds": round(self._last - t, 3),
            "finish_reason": r.choices[0].finish_reason,
        }
