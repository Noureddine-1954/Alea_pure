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
            base_url=cfg["base_url"],
            api_key=key,
            timeout=cfg.get("timeout_s", 600),
            max_retries=cfg.get("max_retries", 2),
        )
        self._last = 0.0
        self._lock = threading.Lock()  # throttle is shared by worker threads

    def chat(self, messages: list[dict], tools: list[dict] | None, on_text=None) -> dict[str, Any]:
        """One completion. Returns {message: dict, usage: {prompt, completion}, seconds}.
        With on_text, the reply is streamed: on_text(delta) gets each piece of text."""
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
        if on_text is not None:
            return self._stream(kw, on_text, t)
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

    def _stream(self, kw: dict[str, Any], on_text, t: float) -> dict[str, Any]:
        """Same result as chat(), assembled from streamed chunks (text and tool-call fragments)."""
        text, calls, finish, usage = [], {}, None, None
        stream = self.client.chat.completions.create(
            **kw, stream=True, stream_options={"include_usage": True}
        )
        for chunk in stream:
            usage = chunk.usage or usage
            if not chunk.choices:
                continue
            ch = chunk.choices[0]
            finish = ch.finish_reason or finish
            if ch.delta.content:
                text.append(ch.delta.content)
                on_text(ch.delta.content)
            for tc in ch.delta.tool_calls or []:
                c = calls.setdefault(tc.index, {"id": "", "name": "", "arguments": ""})
                c["id"] = tc.id or c["id"]
                if tc.function:
                    c["name"] += tc.function.name or ""
                    c["arguments"] += tc.function.arguments or ""
        self._last = time.monotonic()
        out: dict[str, Any] = {"role": "assistant", "content": "".join(text)}
        if calls:
            out["tool_calls"] = [
                {
                    "id": c["id"],
                    "type": "function",
                    "function": {"name": c["name"], "arguments": c["arguments"]},
                }
                for _, c in sorted(calls.items())
            ]
        return {
            "message": out,
            "usage": {
                "prompt": getattr(usage, "prompt_tokens", 0) or 0,
                "completion": getattr(usage, "completion_tokens", 0) or 0,
            },
            "seconds": round(self._last - t, 3),
            "finish_reason": finish,
        }
