"""Load model and setting configs (YAML, ${VAR} expanded) and prompt files."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from alea import ROOT

CONFIGS = ROOT / "configs"
PROMPTS = Path(__file__).parent / "prompts"


def _load(path: Path) -> dict[str, Any]:
    # model files: /goinfre/$USER/models on the iMac, /kaggle/working/models on Kaggle (set by kaggle/setup.sh)
    load_dotenv(ROOT / ".env")  # API keys for remote configs; never overrides the shell
    os.environ.setdefault("ALEA_MODELS_DIR", f"/goinfre/{os.environ.get('USER', 'user')}/models")
    if not path.exists():
        known = ", ".join(sorted(p.stem for p in path.parent.glob("*.yaml")))
        raise FileNotFoundError(f"no config {path.name} in {path.parent}; known: {known}")
    return yaml.safe_load(os.path.expandvars(path.read_text(encoding="utf-8")))


def model_config(name: str) -> dict[str, Any]:
    return _load(CONFIGS / "models" / f"{name}.yaml")


def setting_config(name: str) -> dict[str, Any]:
    return _load(CONFIGS / "settings" / f"{name.lower()}.yaml")


def prompt(name: str, lang: str) -> str:
    return (PROMPTS / f"{name}_{lang}.md").read_text(encoding="utf-8").strip()
