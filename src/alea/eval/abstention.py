"""Abstention rule from the concept paper: answer only if the expected loss of answering is below the abstention loss.

Predicted success p for (model, setting, chapter) = mean of a Beta(1,1) posterior fitted on OTHER families (held out),
answer if (1 - p) * loss_wrong < loss_abstain. Tuned on dev; frozen in configs/frozen-v1.yaml for test.
"""

from __future__ import annotations

from collections import defaultdict

from alea.eval.stats import beta_posterior, brier


def heldout_predictions(rows: list[dict]) -> list[tuple[float, bool, dict]]:
    """For each solvable row, p from rows of the same model/setting/chapter but other families."""
    solv = [r for r in rows if r["expected_status"] == "answered"]
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in solv:
        groups[(r["model"], r["setting"], r["chapter"])].append(r)
    out = []
    for r in solv:
        others = [
            o
            for o in groups[(r["model"], r["setting"], r["chapter"])]
            if o["family"] != r["family"]
        ]
        s = sum(o["correct"] for o in others)
        out.append((beta_posterior(s, len(others) - s)["mean"], r["correct"], r))
    return out


def evaluate(rows: list[dict], loss_wrong: float = 1.0, loss_abstain: float = 0.3) -> dict:
    preds = heldout_predictions(rows)
    if not preds:
        return {"n": 0}
    answer = [(p, ok) for p, ok, _ in preds if (1 - p) * loss_wrong < loss_abstain]
    n = len(preds)
    return {
        "n": n,
        "brier_heldout": brier([p for p, _, _ in preds], [ok for _, ok, _ in preds]),
        "threshold_p": 1 - loss_abstain / loss_wrong,
        "coverage_with_rule": len(answer) / n,
        "accuracy_when_answering_with_rule": (sum(ok for _, ok in answer) / len(answer))
        if answer
        else None,
        "expected_loss_with_rule": (
            sum((not ok) * loss_wrong for _, ok in answer) + (n - len(answer)) * loss_abstain
        )
        / n,
        "expected_loss_always_answer": sum((not ok) * loss_wrong for _, ok, _ in preds) / n,
    }
