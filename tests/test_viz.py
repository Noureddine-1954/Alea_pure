"""Snapshot tests per plot type: the figure spec is the snapshot; files must exist and be valid."""

from pathlib import Path

import pytest

from alea.tools import Context, call

SNAPSHOTS = {
    "pmf": (
        {"law": "binomial", "params": {"n": 4, "p": "1/2"}, "shade": [3, 4]},
        {
            "kind": "pmf",
            "type": "pmf",
            "title": "B(4, 1/2)",
            "x": [0.0, 1.0, 2.0, 3.0, 4.0],
            "p": [0.0625, 0.25, 0.375, 0.25, 0.0625],
            "shade": [3.0, 4.0],
        },
    ),
    "cdf": (
        {"law": "binomial", "params": {"n": 2, "p": "1/2"}, "kind": "cdf"},
        {
            "kind": "cdf",
            "type": "cdf",
            "title": "B(2, 1/2)",
            "x": [0.0, 1.0, 2.0],
            "F": [0.25, 0.75, 1.0],
        },
    ),
    "pdf": (
        {"law": "exponential", "params": {"lam": 1}, "kind": "pdf"},
        {"kind": "pdf", "type": "pdf", "title": "E(1)", "xlim": [-0.6, 6.6], "shade": None},
    ),
}


@pytest.fixture
def ctx(tmp_path):
    return Context(fig_dir=tmp_path)


def _check_files(fig):
    png, svg = Path(fig["png"]), Path(fig["svg"])
    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert svg.read_text().lstrip().startswith("<?xml")


@pytest.mark.parametrize("kind", sorted(SNAPSHOTS))
def test_distribution_snapshots(kind, ctx):
    args, spec = SNAPSHOTS[kind]
    r = call("plot_distribution", args, ctx)
    assert r["figure"]["spec"] == spec
    _check_files(r["figure"])


def test_tree_snapshot(ctx):
    r = call(
        "plot_tree",
        {
            "stages": [
                {
                    "label": "M1",
                    "p": "0.4",
                    "children": [{"label": "D", "p": "0.05"}, {"label": "¬D", "p": "0.95"}],
                },
                {"label": "M2", "p": "0.6"},
            ],
            "title": "usines",
        },
        ctx,
    )
    assert r["figure"]["spec"] == {
        "kind": "tree",
        "type": "tree",
        "title": "usines",
        "depth": 2,
        "leaves": 3,
        "paths": [
            {"path": ["0.4", "0.05"], "labels": ["M1", "D"]},
            {"path": ["0.4", "0.95"], "labels": ["M1", "¬D"]},
            {"path": ["0.6"], "labels": ["M2"]},
        ],
    }
    _check_files(r["figure"])


def test_venn3_snapshot(ctx):
    sizes = {"A": 10, "B": 8, "C": 6, "A&B": 3, "A&C": 2, "B&C": 1, "A&B&C": 1}
    r = call("plot_venn", {"sizes": sizes, "total": 25}, ctx)
    assert r["figure"]["spec"]["regions"] == {
        "A": "6",
        "B": "5",
        "C": "4",
        "A&B": "2",
        "A&C": "1",
        "B&C": "0",
        "A&B&C": "1",
    }
    assert r["figure"]["spec"]["universe"] == "6"
    _check_files(r["figure"])


def test_joint_snapshot(ctx):
    call(
        "make_joint",
        {"x_values": [0, 1], "y_values": [0, 1], "table": [["1/4", "1/4"], ["1/2", 0]]},
        ctx,
    )
    r = call("plot_joint", {"joint_id": "joint_1"}, ctx)
    assert r["figure"]["spec"]["table"] == [["1/4", "1/4"], ["1/2", "0"]]
    _check_files(r["figure"])


def test_convergence_snapshot(ctx):
    call("make_space", {"kind": "coins"}, ctx)
    call("make_event", {"space_id": "space_1", "outcomes": [["P"]]}, ctx)
    call("simulate", {"target_id": "ev_1", "n": 1000, "seed": 3}, ctx)
    spec = call("plot_convergence", {"sim_id": "sim_1"}, ctx)["figure"]["spec"]
    assert spec["n"] == 1000 and spec["exact"] == 0.5 and abs(spec["final"] - 0.5) < 0.06


def test_density_cdf_and_continuous_errors(ctx):
    call("make_density", {"pieces": [{"expression": "1", "a": 0, "b": 1}]}, ctx)
    r = call("plot_distribution", {"rv_id": "rv_1", "kind": "cdf"}, ctx)
    assert r["figure"]["spec"]["type"] == "cdf"
    assert call("plot_distribution", {"rv_id": "rv_1", "kind": "pmf"}, ctx)["error"].startswith(
        "a continuous variable has a PDF"
    )
    assert call("plot_distribution", {}, ctx)["error"] == "give rv_id, or law + params"
    assert (
        call(
            "plot_distribution",
            {"law": "normal", "params": {"mu": 0, "sigma": 1}, "shade": [1]},
            ctx,
        )["error"]
        == "shade must be [a, b]"
    )
