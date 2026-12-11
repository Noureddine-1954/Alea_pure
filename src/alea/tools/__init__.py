"""Tool layer: schemas, registry, validator, object store."""

from alea.tools.registry import TOOLS, Context
from alea.tools.validator import call


def openai_tools(include_ui_only: bool = False) -> list[dict]:
    """Tool definitions in the OpenAI function-calling format (llama-server, Groq, OpenRouter)."""
    out = []
    for t in TOOLS.values():
        if t.ui_only and not include_ui_only:
            continue
        schema = _clean(t.args.model_json_schema())
        out.append(
            {
                "type": "function",
                "function": {"name": t.name, "description": t.description, "parameters": schema},
            }
        )
    return out


def _clean(s):
    """Drop pydantic 'title' keys to save tokens; keep everything else."""
    if isinstance(s, dict):
        return {k: _clean(v) for k, v in s.items() if not (k == "title" and isinstance(v, str))}
    if isinstance(s, list):
        return [_clean(v) for v in s]
    return s


__all__ = ["TOOLS", "Context", "call", "openai_tools"]
