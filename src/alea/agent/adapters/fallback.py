"""Online first, local backup: Groq answers while it can; on a rate limit, an oversize request
or no network, the conversation continues on the local llama-server (started on first need)."""

from __future__ import annotations

import atexit
import os
import signal
import subprocess
import sys
import time
import urllib.request
from typing import Any

from alea import ROOT

COOLDOWN_S = 60  # after a primary failure, stay local this long before trying online again
MAX_WAIT_S = 20  # a per-minute limit asking for a shorter wait is waited out, not sent local


def _retry_after(e: Exception) -> float | None:
    try:
        return float(e.response.headers["retry-after"])  # type: ignore[attr-defined]
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


def _up(base_url: str) -> bool:
    try:
        with urllib.request.urlopen(base_url.removesuffix("/v1") + "/health", timeout=2) as r:
            return r.status == 200
    except OSError:
        return False


def exit_cleanly_on_signals() -> None:
    """kill / closing the terminal run atexit too, so a llama-server we started is stopped.
    Call from the main thread of long-running apps (web UI, terminal chat)."""
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, lambda *_: sys.exit(0))


def is_local(cfg: dict[str, Any]) -> bool:
    return str(cfg.get("base_url", "")).startswith("http://127.0.0.1")


def ensure_server(cfg: dict[str, Any], wait_s: int = 120) -> None:
    """Start scripts/serve_local.sh for a local config unless its server already answers;
    stop it when Python exits. Port from base_url, model from gguf, extras from serve_env."""
    base_url = cfg["base_url"]
    if _up(base_url):
        return
    env = {**os.environ, **{k: str(v) for k, v in (cfg.get("serve_env") or {}).items()}}
    env["PORT"] = base_url.rsplit(":", 1)[1].split("/")[0]
    if cfg.get("gguf"):
        env["GGUF"] = cfg["gguf"]
    goinfre = os.environ.get("GOINFRE", f"/goinfre/{os.environ.get('USER')}")
    log_path = os.path.join(goinfre, "llama-server.log")
    with open(log_path, "w") as log:
        p = subprocess.Popen(
            ["bash", str(ROOT / "scripts/serve_local.sh")], stdout=log, stderr=log, env=env
        )
    atexit.register(p.terminate)
    for _ in range(wait_s):
        if _up(base_url):
            return
        if p.poll() is not None:
            raise RuntimeError(f"local llama-server exited, see {log_path}")
        time.sleep(1)
    raise RuntimeError(f"local llama-server not ready after {wait_s} s, see {log_path}")


class FallbackAdapter:
    """cfg: primary, backup (model config names). `last_used` names the model of the last call."""

    def __init__(
        self, cfg: dict[str, Any], make=None, load=None, start=ensure_server, sleep=time.sleep
    ):
        from alea.agent.config import model_config
        from alea.agent.loop import make_adapter

        load, self._make, self._start = load or model_config, make or make_adapter, start
        self.cfg, self._sleep = cfg, sleep
        self.backup_cfg = load(cfg["backup"])
        self._backup = None
        self._down_until = 0.0
        self.last_used: str | None = None
        self.last_error: str | None = None
        try:  # fail fast: no SDK retries on the primary, the backup is the retry
            self.primary = self._make({**load(cfg["primary"]), "max_retries": 0})
        except RuntimeError as e:  # e.g. GROQ_API_KEY not set: local only
            self.primary, self.last_error = None, str(e)

    def chat(self, messages: list[dict], tools: list[dict] | None, on_text=None) -> dict[str, Any]:
        streamed = []  # text already shown: once the primary has spoken, no silent switch

        def tee(d: str) -> None:
            streamed.append(d)
            on_text(d)

        kw = {"on_text": tee} if on_text else {}
        if self.primary and time.monotonic() >= self._down_until:
            for attempt in range(2):
                try:
                    r = self.primary.chat(messages, tools, **kw)
                    self.last_used, self.last_error = self.cfg["primary"], None
                    return r
                except Exception as e:  # rate limit, 413, network, auth: all go local
                    if streamed:  # failed mid-answer: the user saw part of it, so report
                        raise
                    self.last_error = f"{type(e).__name__}: {str(e)[:120]}"
                    wait = _retry_after(e)
                    if attempt == 0 and wait is not None and wait <= MAX_WAIT_S:
                        self._sleep(wait)
                        continue
                    self._down_until = time.monotonic() + COOLDOWN_S
                    break
        if self._backup is None:
            if is_local(self.backup_cfg):
                self._start(self.backup_cfg)
            self._backup = self._make(self.backup_cfg)
        self.last_used = self.cfg["backup"]
        return self._backup.chat(messages, tools, **kw)
