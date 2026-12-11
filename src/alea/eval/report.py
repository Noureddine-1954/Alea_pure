"""Write reports/<run-id>/report.md: metrics, paired statistics, family heatmap, compute chart, failures, configs."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from alea import ROOT  # noqa: E402
from alea.eval import metrics as M  # noqa: E402
from alea.eval import stats as ST  # noqa: E402
from alea.eval.grade import grade  # noqa: E402
from alea.eval.runner import RUNS, problem_index  # noqa: E402

REPORTS = ROOT / "reports"


def load_rows(run_id: str) -> tuple[list[dict], list[dict]]:
    root = RUNS / run_id
    merged = root / "merged.jsonl"
    files = [merged] if merged.exists() else sorted(root.glob("*/*/shard-*.jsonl"))
    recs = [
        json.loads(line)
        for f in files
        for line in f.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    problems = {split: problem_index(split) for split in {r.get("split", "dev") for r in recs}}
    rows = []
    for rec in recs:
        problem = problems[rec.get("split", "dev")].get(rec["problem_id"])
        if problem is not None:
            rows.append(grade(problem, rec))
    return rows, recs


def _pct(x) -> str:
    return "–" if x is None else f"{100 * x:.1f}%"


def heatmap(fam: dict, out: Path) -> None:
    cols = sorted({k for d in fam.values() for k in d})
    fams = list(fam)
    a = np.array([[fam[f].get(c, np.nan) for c in cols] for f in fams])
    fig, ax = plt.subplots(figsize=(1.2 + 0.9 * len(cols), 0.8 + 0.28 * len(fams)), dpi=110)
    ax.imshow(a, cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(cols)), cols, rotation=30, ha="right", fontsize=8)
    ax.set_yticks(range(len(fams)), fams, fontsize=7)
    for i in range(len(fams)):
        for j in range(len(cols)):
            if not np.isnan(a[i, j]):
                ax.text(j, i, f"{a[i, j]:.0%}", ha="center", va="center", fontsize=6)
    ax.set_title("Accuracy by family")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def compute_chart(tab: dict, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.5, 4), dpi=110)
    for (m, s), v in tab.items():
        ax.scatter(v["latency_p50"], v["accuracy"], s=40)
        ax.annotate(
            f"{m}/{s}",
            (v["latency_p50"], v["accuracy"]),
            fontsize=7,
            xytext=(3, 3),
            textcoords="offset points",
        )
    ax.set_xlabel("median seconds per problem")
    ax.set_ylabel("accuracy")
    ax.set_ylim(-0.02, 1.02)
    ax.set_title("Compute time vs accuracy")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def write_report(run_id: str) -> Path:
    rows, recs = load_rows(run_id)
    if not rows:
        raise ValueError(f"no graded rows for run {run_id!r}")
    out = REPORTS / run_id
    out.mkdir(parents=True, exist_ok=True)
    tab = M.table(rows)
    fam = M.by_family(rows)
    heatmap(fam, out / "family_heatmap.png")
    compute_chart(tab, out / "compute_vs_accuracy.png")
    L = [f"# Alea evaluation report: `{run_id}`", ""]
    commits = sorted({r.get("commit") for r in recs})
    shas = sorted({f"{r['model']}: {r.get('model_sha256')}" for r in recs})
    L += [
        f"- Commit(s): {', '.join(map(str, commits))}",
        f"- Model files: {'; '.join(shas)}",
        f"- Traces: {len(recs)}; graded rows: {len(rows)}",
        "",
    ]
    L += [
        "## Metrics per model × setting",
        "",
        "| model | setting | N | accuracy | acc. when answering | coverage | raw acc. | provenance fails | tool validity | calls/problem | retries | cap hits | errors | recall@5 (gold chunk) | tokens in/out | p50 / p90 s |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for (m, s), v in tab.items():
        L.append(
            f"| {m} | {s} | {v['N']} | {_pct(v['accuracy'])} | {_pct(v['accuracy_when_answering'])} | {_pct(v['coverage'])} | {_pct(v['raw_accuracy'])} | "
            f"{v['provenance_fail']} | {_pct(v['tool_validity'])} | {v['tool_calls_per_problem']:.1f} | {v['retries']} | {v['cap_hits']} | {v['errors']} | "
            f"{_pct(v['recall5_chunks'])} | {v['tokens_in']:.0f} / {v['tokens_out']:.0f} | {v['latency_p50']:.0f} / {v['latency_p90']:.0f} |"
        )
    L += [
        "",
        "Accuracy = C/N; in S3/S4 an answer counts as correct only if its value appears in a tool result (provenance). "
        "Raw acc. ignores provenance. N counts solvable problems; clarifications, abstentions and errors stay in N.",
        "",
    ]
    L += [
        "## S4 versus the other settings (paired, same problems)",
        "",
        "| model | comparison | n | S4 only | other only | McNemar p | Δ accuracy [95% family bootstrap] |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in sorted({k[0] for k in tab}):
        for other in ("s1", "s2", "s3"):
            pairs = ST.paired(rows, m, "s4", other)
            if pairs:
                mc, bd = ST.mcnemar(pairs), ST.bootstrap_diff(pairs)
                L.append(
                    f"| {m} | S4 vs {other.upper()} | {mc['n']} | {mc['a_only']} | {mc['b_only']} | {mc['p_value']:.3g} | "
                    f"{100 * bd['diff']:+.1f} pts [{100 * bd['lo']:+.1f}, {100 * bd['hi']:+.1f}] ({bd['families']} families) |"
                )
    L += [
        "",
        "With few problems per family these intervals are wide; the smoke run is a pipeline check, not a result.",
        "",
    ]
    L += [
        "## Accuracy by family",
        "",
        "![family heatmap](family_heatmap.png)",
        "",
        "## Compute time vs accuracy",
        "",
        "![compute](compute_vs_accuracy.png)",
        "",
    ]
    fails = [r for r in rows if not r["correct"] and r["expected_status"] == "answered"][:10]
    L += ["## Failure cases (first 10)", ""]
    byid = {(r["problem_id"], r["setting"], r["model"]): r for r in recs}
    for r in fails:
        rec = byid[(r["problem_id"], r["setting"], r["model"])]
        got = ((rec.get("final") or {}).get("answer") or {}).get("value")
        L.append(
            f"- `{r['problem_id']}` {r['model']}/{r['setting']}: status {r['status']}, answer `{got}`; {r['reason']}"
            + ("" if r["provenance_ok"] else f"; provenance: {r['provenance_reason']}")
            + (f"; error: {rec.get('error')}" if rec.get("error") else "")
        )
    L += ["", "## Configs", ""]
    seen = set()
    for rec in recs:
        k = (rec["model"], rec["setting"])
        if k not in seen:
            seen.add(k)
            L += [
                f"<details><summary>{k[0]} / {k[1]}</summary>",
                "",
                "```json",
                json.dumps(rec.get("config", {}), indent=1, default=str),
                "```",
                "</details>",
                "",
            ]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "metrics.json").write_text(
        json.dumps({f"{m}/{s}": v for (m, s), v in tab.items()}, indent=1), encoding="utf-8"
    )
    return out / "report.md"
