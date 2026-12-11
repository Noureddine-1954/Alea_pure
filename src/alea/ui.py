"""Chat session logic shared by the web page (apps/chat) and `alea chat` in the terminal."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from alea.agent.config import model_config
from alea.agent.loop import make_adapter, solve
from alea.tools import Context

LABELS = {
    "fr": {
        "sources": "Sources",
        "tools": "Appels d'outils",
        "none": "aucun",
        "status": "Statut",
        "error": "Erreur",
    },
    "en": {
        "sources": "Sources",
        "tools": "Tool calls",
        "none": "none",
        "status": "Status",
        "error": "Error",
    },
}


# Shown in the web UI, in this order, only when available(); labels are (fr, en).
CHOICES = {
    "online-local": (
        "En ligne, secours local (Qwen 27B · Qwen 4B)",
        "Online, local backup (Qwen 27B · Qwen 4B)",
    ),
    "groq-qwen3.8-27b": ("En ligne, rapide (Qwen 27B)", "Online, fast (Qwen 27B)"),
    "groq-gpt-oss-120b": (
        "En ligne, le plus fort (gpt-oss 120B)",
        "Online, strongest (gpt-oss 120B)",
    ),
    "qwen35-4b-chat": ("Local, sans limite (Qwen 4B)", "Local, no limits (Qwen 4B)"),
    "qwen3-0.6b": ("Local, instantané (Qwen 0.6B)", "Local, instant (Qwen 0.6B)"),
}
SETTINGS = {
    "s4": ("Cours + outils, le plus fiable", "Course + tools, most reliable"),
    "s3": ("Outils de calcul exact", "Exact calculation tools"),
    "s2": ("Extraits du cours", "Course excerpts"),
    "s1": ("Modèle seul, le plus rapide", "Model only, fastest"),
}


def available(name: str) -> bool:
    """True when the config can run now: its API key is set, or its model file and llama-server exist."""
    from alea.agent.adapters.fallback import is_local

    cfg = model_config(name)
    if cfg["adapter"] == "fallback":
        return available(cfg["primary"]) or available(cfg["backup"])
    if is_local(cfg):
        llama = Path(os.environ.get("LLAMA_DIR", f"/goinfre/{os.environ.get('USER')}/llama.cpp"))
        return (llama / "llama-server").exists() and Path(cfg.get("gguf", "")).is_file()
    return bool(os.environ.get(cfg.get("api_key_env", ""), "")) if cfg.get("api_key_env") else True


@dataclass
class Session:
    model: str = "online-local"
    setting: str = "s4"
    lang: str = "fr"
    trace_path: Path = Path("runs/chat/traces.jsonl")
    history: list[dict] = field(default_factory=list)  # model-facing turns (text only)
    ctx: Context | None = None
    adapter: Any = None
    last: dict[str, Any] | None = None

    def reset(self) -> None:
        self.history, self.ctx, self.adapter = [], None, None

    def ask(self, message: str, search=None, on_event=None) -> dict[str, Any]:
        if self.adapter is None:
            from alea.agent.adapters.fallback import ensure_server, is_local

            cfg = model_config(self.model)
            if is_local(cfg):  # local-only choice: start its llama-server on first question
                ensure_server(cfg)
            self.adapter = make_adapter(cfg)
        if self.ctx is None:
            self.ctx = Context(
                lang=self.lang, fig_dir=self.trace_path.parent / "figures", search=search
            )
        rec = solve(
            message,
            self.model,
            self.setting,
            self.lang,
            adapter=self.adapter,
            trace_path=self.trace_path,
            history=self.history,
            ctx=self.ctx,
            on_event=on_event,
        )
        self.history += [
            {"role": "user", "content": message},
            {"role": "assistant", "content": rec["answer_text"]},
        ]
        self.last = rec
        return rec


def visible_text(answer: str) -> str:
    """Answer without the machine-readable alea_final block (shown in the trace panel instead)."""
    m = re.search(r'\{\s*"alea_final"', answer)  # gpt-oss puts a newline after the brace
    if not m:
        return answer.strip()
    head = answer[: m.start()].rstrip()
    return head.removesuffix("```json").rstrip().removesuffix("```").rstrip()


def streaming_text(answer: str) -> str:
    """visible_text() for an answer still arriving: also holds back a tail that may be the start
    of the alea_final block (```json / { / "alea_…), so it never flashes on screen."""
    shown = visible_text(answer)
    for m in re.finditer(r"(?m)^[ \t]*(```|\{)", shown):  # earliest start that fits
        tail = re.sub(r"\s+", "", shown[m.start() :])
        if any(
            t.startswith(tail)
            for t in ('```json{"alea_final"', '```{"alea_final"', '{"alea_final"')
        ):
            return shown[: m.start()].rstrip()
    return shown


def trace_markdown(rec: dict[str, Any], lang: str) -> str:
    L = LABELS[lang]
    final = rec.get("final") or {}
    lines = [
        f"**{L['status']}**: `{rec['status']}`"
        + (f" ({L['error']}: {rec['error']})" if rec.get("error") else "")
    ]
    srcs = sorted(set(rec.get("retrieved", [])) | set(final.get("sources", [])))
    lines.append(f"**{L['sources']}**: " + (", ".join(f"`{s}`" for s in srcs) or L["none"]))
    lines.append(f"**{L['tools']}** ({len(rec.get('tool_calls', []))}):")
    for c in rec.get("tool_calls", []):
        res = c["result"]
        out = res.get("error") or res.get("exact") or res.get("caption", "")
        mark = "❌" if c["is_error"] else "✅"
        args = (
            c["arguments"]
            if isinstance(c["arguments"], str)
            else json.dumps(c["arguments"], ensure_ascii=False)
        )
        lines.append(f"- {mark} `{c['name']}({args[:160]})` → `{str(out)[:120]}`")
        for s in res.get("steps", [])[:4]:
            lines.append(f"    - {s}")
    lines.append(
        f"\n`tokens {rec['tokens']['prompt']}/{rec['tokens']['completion']}, {rec['seconds']:.0f} s, model {rec['model']}, setting {rec['setting']}`"
    )
    return "\n".join(lines)


def chat_messages(rec: dict[str, Any]) -> list[dict[str, Any]]:
    """Assistant messages for the Chatbot: the text, then one message per figure."""
    out = [{"role": "assistant", "content": visible_text(rec["answer_text"]) or "…"}]
    for f in rec.get("figures", []):
        out.append({"role": "assistant", "content": {"path": f["png"], "alt_text": f["caption"]}})
    return out
