"""Shared figure helpers: Agg backend, consistent style, PNG + SVG output."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK = "#1f2937"
ACCENT = "#2563eb"
SHADE = "#f59e0b"
MUTED = "#9ca3af"


@dataclass
class Figure:
    png: str
    svg: str
    caption: str
    spec: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"png": self.png, "svg": self.svg, "caption": self.caption, "spec": self.spec}


def new(figsize=(6.4, 4.0)):
    plt.rcParams.update(
        {
            "svg.hashsalt": "alea",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    fig, ax = plt.subplots(figsize=figsize, dpi=110)
    return fig, ax


def save(fig, out_dir: str | Path, kind: str, spec: dict, caption: str) -> Figure:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(json.dumps(spec, sort_keys=True, default=str).encode()).hexdigest()[:10]
    png, svg = out / f"{kind}-{key}.png", out / f"{kind}-{key}.svg"
    fig.tight_layout()
    fig.savefig(png)
    fig.savefig(svg, metadata={"Date": None})
    plt.close(fig)
    return Figure(str(png), str(svg), caption, {"kind": kind, **spec})
