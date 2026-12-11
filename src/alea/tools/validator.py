"""Validate a tool call: JSON, schema (pydantic), then domain rules (raised by the engine)."""

from __future__ import annotations

import json
from typing import Any

from pydantic import ValidationError

from alea.engine.steps import EngineError, use_lang
from alea.tools.errors import ToolError
from alea.tools.registry import TOOLS, Context, format_result


def _pydantic_msg(name: str, e: ValidationError) -> str:
    parts = []
    for err in e.errors()[:4]:
        loc = ".".join(str(x) for x in err["loc"]) or "arguments"
        msg = err["msg"]
        if err["type"] == "extra_forbidden":
            allowed = ", ".join(TOOLS[name].args.model_fields)
            msg = f"unexpected argument; allowed: {allowed}"
        elif err["type"] == "missing":
            msg = "missing required argument"
        parts.append(f"{loc}: {msg}")
    return f"invalid arguments for {name}: " + "; ".join(parts)


def parse_args(name: str, raw: str | dict | None) -> Any:
    if name not in TOOLS:
        close = [t for t in TOOLS if t.startswith(name[:4])][:5]
        hint = f"; did you mean {', '.join(close)}?" if close else ""
        raise ToolError(f"unknown tool {name!r}{hint}")
    if raw is None or raw == "":
        raw = {}
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ToolError(
                f"arguments for {name} are not valid JSON: {e.msg} at position {e.pos}"
            ) from None
    if not isinstance(raw, dict):
        raise ToolError(f"arguments for {name} must be a JSON object")
    try:
        return TOOLS[name].args.model_validate(raw)
    except ValidationError as e:
        raise ToolError(_pydantic_msg(name, e)) from None


def call(
    name: str, raw: str | dict | None, ctx: Context, allow_ui_only: bool = False
) -> dict[str, Any]:
    """Run one tool call. Never raises for bad input: returns {'is_error': True, 'error': ...}."""
    try:
        if name in TOOLS and TOOLS[name].ui_only and not allow_ui_only:
            raise ToolError(f"tool {name!r} is not available in this setting")
        args = parse_args(name, raw)
        with use_lang(ctx.lang):
            out = TOOLS[name].fn(args, ctx)
        return {"is_error": False, **format_result(out, ctx)}
    except (ToolError, EngineError) as e:
        return {"is_error": True, "error": str(e)}
    except (ZeroDivisionError, OverflowError, RecursionError, NotImplementedError) as e:
        return {"is_error": True, "error": f"{name} failed: {type(e).__name__}: {e}"[:300]}
