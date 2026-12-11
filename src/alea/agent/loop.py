"""Agent loop: one problem, one setting, one model -> a trace dict (also written as JSONL)."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from alea.agent import config as CFG
from alea.agent.final import parse_final
from alea.agent.trace import commit, model_sha256, write_jsonl
from alea.tools import Context, call, openai_tools

MAX_CHUNK_CHARS = 900  # per inserted course chunk; same in S2 and S4
FORMAT_REMINDER = {
    "fr": "Termine ta réponse par le bloc JSON alea_final (erreur : {err}).",
    "en": "End your answer with the alea_final JSON block (error: {err}).",
}


def make_adapter(cfg: dict[str, Any]):
    if cfg["adapter"] == "mock":
        from alea.agent.adapters.mock import MockAdapter

        return MockAdapter(cfg)
    if cfg["adapter"] == "router":
        from alea.agent.adapters.router import RouterAdapter

        return RouterAdapter(cfg)
    if cfg["adapter"] == "openai_compat":
        from alea.agent.adapters.openai_compat import OpenAICompat

        return OpenAICompat(cfg)
    raise ValueError(f"unknown adapter {cfg['adapter']!r}")


def _compact(schema: Any, top: bool = True) -> Any:
    """Drop nested field descriptions (keeps tool descriptions) to fit small contexts."""
    if isinstance(schema, dict):
        return {
            k: _compact(v, False)
            for k, v in schema.items()
            if not (k == "description" and not top and isinstance(v, str))
        }
    if isinstance(schema, list):
        return [_compact(v, False) for v in schema]
    return schema


def tool_defs(compact: bool, ui_tools: bool = False) -> list[dict]:
    defs = openai_tools(include_ui_only=ui_tools)
    if compact:
        for d in defs:
            d["function"]["parameters"] = _compact(d["function"]["parameters"])
    return defs


def retrieve(problem: str, setting: dict[str, Any]) -> list[dict]:
    from alea.rag.index import default_index
    from alea.rag.rank import RANKERS

    chunks = RANKERS[setting.get("ranker", "balanced")](
        default_index(), problem, setting.get("k", 5)
    )
    return [{"id": c.id, "title": c.title, "text": c.text[:MAX_CHUNK_CHARS]} for c in chunks]


def build_messages(
    problem: str, setting: dict[str, Any], lang: str, chunks: list[dict]
) -> list[dict]:
    system = CFG.prompt("core", lang)
    if setting["tools"]:
        system += "\n\n" + CFG.prompt("tools", lang)
    user = problem
    if setting["rag"]:
        ctx = "\n\n".join(f"[{c['id']}] {c['title']}\n{c['text']}" for c in chunks)
        user = f"{CFG.prompt('rag', lang)}\n\n{ctx}\n\n---\n\n{problem}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def solve(
    problem: str,
    model: str | dict = "qwen35-4b",
    setting: str | dict = "s4",
    lang: str = "fr",
    adapter: Any = None,
    problem_id: str | None = None,
    trace_path: Path | None = None,
    fig_dir: Path | None = None,
    history: list[dict] | None = None,
    ctx: Context | None = None,
) -> dict[str, Any]:
    mcfg = CFG.model_config(model) if isinstance(model, str) else model
    scfg = CFG.setting_config(setting) if isinstance(setting, str) else setting
    adapter = adapter or make_adapter(mcfg)
    ctx = ctx or Context(lang=lang, fig_dir=fig_dir or Path("runs/figures"))
    ctx.lang = lang
    t0 = time.monotonic()
    chunks = retrieve(problem, scfg) if scfg["rag"] else []
    messages = build_messages(problem, scfg, lang, chunks)
    if history:  # chat: earlier turns go between system and the new user message
        messages = [messages[0], *history, messages[1]]
    ui_tools = (
        bool(ctx.search) and scfg["tools"]
    )  # search_course only in the UI, never in the experiment
    tools = tool_defs(mcfg.get("compact_tools", False), ui_tools) if scfg["tools"] else None
    calls: list[dict] = []
    turns: list[dict] = []
    fails: dict[str, int] = {}
    reminders = scfg.get("format_retries", 1)
    status, reason, final, text = "error", None, None, ""
    cap, retries = scfg.get("max_tool_calls", 12), scfg.get("max_retries", 2)

    for _ in range(cap + reminders + 2):
        try:
            r = adapter.chat(messages, tools)
        except Exception as e:  # network, server crash, context overflow: the attempt ends as error
            reason = f"model call failed: {type(e).__name__}: {str(e)[:300]}"
            break
        turns.append({k: r[k] for k in ("usage", "seconds", "finish_reason")})
        msg = r["message"]
        messages.append(msg)
        if msg.get("tool_calls"):
            if not tools:
                reason = "tool call in a setting without tools"
                break
            for tc in msg["tool_calls"]:
                name, raw = tc["function"]["name"], tc["function"]["arguments"]
                if len(calls) >= cap:
                    reason = f"tool call cap ({cap}) reached"
                    break
                t = time.monotonic()
                res = call(name, raw, ctx, allow_ui_only=ui_tools)
                calls.append(
                    {
                        "name": name,
                        "arguments": raw,
                        "result": res,
                        "is_error": res["is_error"],
                        "seconds": round(time.monotonic() - t, 3),
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": json.dumps(res, ensure_ascii=False),
                    }
                )
                fails[name] = fails.get(name, 0) + 1 if res["is_error"] else 0
                if fails[name] > retries:
                    reason = f"{name} rejected {fails[name]} times in a row (retry cap {retries})"
                    break
            if reason:
                break
            continue
        text = msg.get("content") or ""
        final, err = parse_final(text)
        if final:
            status = final["status"]
            break
        if reminders <= 0:
            reason = err
            break
        reminders -= 1
        messages.append({"role": "user", "content": FORMAT_REMINDER[lang].format(err=err)})
    else:
        reason = "turn limit reached"

    record = {
        "problem_id": problem_id,
        "problem": problem,
        "lang": lang,
        "model": mcfg["name"],
        "setting": scfg["name"],
        "status": status,
        "error": reason if status == "error" else None,
        "final": final,
        "answer_text": text,
        "retrieved": [c["id"] for c in chunks],
        "tool_calls": calls,
        "figures": [
            c["result"]["figure"] for c in calls if not c["is_error"] and "figure" in c["result"]
        ],
        "turns": turns,
        "tokens": {k: sum(t["usage"][k] for t in turns) for k in ("prompt", "completion")},
        "seconds": round(time.monotonic() - t0, 3),
        "seed": mcfg.get("seed", 0),
        "commit": commit(),
        "model_sha256": model_sha256(mcfg.get("gguf")),
        "config": {"model": mcfg, "setting": scfg},
        "messages": messages,
    }
    if trace_path:
        write_jsonl(trace_path, record)
    return record
