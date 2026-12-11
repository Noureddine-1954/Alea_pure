"""Per-conversation object store: spaces, events, variables, joints, simulations by short id."""

from __future__ import annotations

from collections import Counter
from typing import Any

from alea.tools.errors import ToolError

PREFIX = {
    "Space": "space",
    "Event": "ev",
    "DiscreteRV": "rv",
    "ContinuousRV": "rv",
    "Joint": "joint",
    "Simulation": "sim",
}


class Store:
    def __init__(self) -> None:
        self._objs: dict[str, Any] = {}
        self._n: Counter[str] = Counter()

    def put(self, obj: Any) -> str:
        prefix = PREFIX.get(type(obj).__name__, "obj")
        self._n[prefix] += 1
        oid = f"{prefix}_{self._n[prefix]}"
        self._objs[oid] = obj
        return oid

    def get(self, oid: str, *types: type) -> Any:
        if oid not in self._objs:
            known = ", ".join(sorted(self._objs)) or "none yet"
            raise ToolError(f"unknown id {oid!r}; existing ids: {known}")
        obj = self._objs[oid]
        if types and not isinstance(obj, types):
            want = " or ".join(PREFIX.get(t.__name__, t.__name__) for t in types)
            raise ToolError(f"{oid!r} is a {type(obj).__name__}, expected a {want} id")
        return obj

    def ids(self) -> list[str]:
        return list(self._objs)
