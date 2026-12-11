"""Chat session logic for the Gradio app (kept out of the UI file so it can be tested)."""

from __future__ import annotations

import json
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


@dataclass
class Session:
    model: str = "qwen35-4b"
    setting: str = "s4"
    lang: str = "fr"
    trace_path: Path = Path("runs/chat/traces.jsonl")
    history: list[dict] = field(default_factory=list)  # model-facing turns (text only)
    ctx: Context | None = None
    adapter: Any = None
    last: dict[str, Any] | None = None

    def reset(self) -> None:
        self.history, self.ctx, self.adapter = [], None, None

    def ask(self, message: str, search=None) -> dict[str, Any]:
        if self.adapter is None:
            self.adapter = make_adapter(model_config(self.model))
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
        )
        self.history += [
            {"role": "user", "content": message},
            {"role": "assistant", "content": rec["answer_text"]},
        ]
        self.last = rec
        return rec


def visible_text(answer: str) -> str:
    """Answer without the machine-readable alea_final block (shown in the trace panel instead)."""
    i = answer.find('{"alea_final"')
    if i < 0:
        return answer.strip()
    head = answer[:i].rstrip()
    return head.removesuffix("```json").rstrip().removesuffix("```").rstrip()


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
