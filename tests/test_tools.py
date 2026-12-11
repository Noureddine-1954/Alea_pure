"""Every tool: one valid call, one invalid call, and the exact error message."""

import json

import pytest

from alea.tools import TOOLS, Context, call, openai_tools


@pytest.fixture
def ctx(tmp_path):
    c = Context(fig_dir=tmp_path)
    setup = [
        ("make_space", {"kind": "die", "params": {"n": 2}}),  # space_1
        (
            "make_event",
            {"space_id": "space_1", "predicate": {"sum": {"op": "==", "value": 7}}},
        ),  # ev_1
        (
            "make_event",
            {
                "space_id": "space_1",
                "predicate": {"position": {"index": 0, "value": 4}},
                "name": "B",
            },
        ),  # ev_2
        (
            "make_rv",
            {"values": [-1, 1], "probs": ["2/3", "1/3"], "name": "G"},
        ),  # rv_1 (paper dice game)
        ("make_density", {"pieces": [{"expression": "-2*x+2", "a": 0, "b": 1}]}),  # rv_2
        (
            "make_joint",
            {
                "x_values": [0, 1],
                "y_values": [0, 1, 2],
                "table": [["1/20", "1/4", 0], ["17/60", "1/4", "1/6"]],
            },
        ),  # joint_1
        ("simulate", {"target_id": "ev_1", "n": 2000, "seed": 1}),  # sim_1
    ]
    for name, args in setup:
        r = call(name, args, c)
        assert not r["is_error"], r
    return c


# tool -> (valid args, expected exact value or None, invalid args, exact error message)
CASES = {
    "factorial": ({"n": 5}, "120", {"n": -1}, "n = -1 is out of range, expected 0 <= n <= 1000"),
    "arrangements": (
        {"n": 6, "p": 3},
        "120",
        {"n": 3, "p": 5},
        "without repetition p must be <= n, got p = 5 > n = 3",
    ),
    "permutations": ({"counts": [1, 1, 2, 1, 1, 1]}, "2520", {}, "give n or counts"),
    "combinations": (
        {"n": 32, "p": 4},
        "35960",
        {"n": 3, "p": 4},
        "without repetition p must be <= n, got p = 4 > n = 3",
    ),
    "multinomial": (
        {"n": 10, "parts": [5, 3, 2]},
        "2520",
        {"n": 10, "parts": [5, 3, 1]},
        "parts sum to 9, expected n = 10",
    ),
    "inclusion_exclusion": (
        {"sizes": {"A": 20, "B": 15, "A&B": 8}},
        "27",
        {"sizes": {"A": 1}},
        "need 2 or 3 sets, got 1: ['A']",
    ),
    "make_space": (
        {"kind": "coins", "params": {"n": 3}},
        "8",
        {"kind": "die", "weights": ["1/2"]},
        "expected 6 weights, got 1",
    ),
    "make_event": (
        {"space_id": "space_1", "predicate": {"all_equal": True}},
        "6",
        {"space_id": "space_9"},
        "unknown id 'space_9'; existing ids: ev_1, ev_2, joint_1, rv_1, rv_2, sim_1, space_1",
    ),
    "set_op": (
        {"op": "inter", "a": "ev_1", "b": "ev_2"},
        "1",
        {"op": "union", "a": "ev_1"},
        "union needs two events",
    ),
    "prob_event": (
        {"event_id": "ev_1"},
        "1/6",
        {"event_id": "rv_1"},
        "'rv_1' is a DiscreteRV, expected a ev id",
    ),
    "conditional_prob": (
        {"p_ab": "1/10", "p_b": "4/10"},
        "1/4",
        {"p_ab": "1/2", "p_b": 0},
        "P(B) must be > 0 to condition on B",
    ),
    "total_probability": (
        {"priors": ["0.3", "0.7"], "likelihoods": ["0.1", "0.2"]},
        "17/100",
        {"priors": ["0.3", "0.6"], "likelihoods": [1, 1]},
        "priors sum to 9/10, expected 1",
    ),
    "bayes": (
        {"priors": ["1/2", "1/2"], "likelihoods": ["3/4", "1/2"]},
        "3/5",
        {"priors": ["1/2", "1/2"], "likelihoods": [0, 0]},
        "P(B) = 0: the observed event is impossible, Bayes does not apply",
    ),
    "check_independence": (
        {"p_a": "1/2", "p_b": "1/3", "p_ab": "1/6"},
        "true",
        {"p_a": "1/2", "p_b": "1/3", "p_ab": "1/2"},
        "P(A∩B) = 1/2 cannot exceed P(A) or P(B)",
    ),
    "make_rv": (
        {"values": [1, 2, 3], "probs": ["1/2", "1/3", "1/6"]},
        "3",
        {"values": [1, 2], "probs": ["1/2", "1/3"]},
        "probs sum to 5/6, expected 1",
    ),
    "rv_from_space": (
        {"space_id": "space_1", "mapping": "sum"},
        "11",
        {"space_id": "space_1", "mapping": "import os"},
        "unknown name(s) ['import', 'os'] in 'import os'; allowed: abs, e, exp, log, max, min, pi, sqrt, x1, x2",
    ),
    "rv_from_function": (
        {"rv_id": "rv_1", "expression": "x^2"},
        "1",
        {"rv_id": "rv_2", "expression": "x"},
        "'rv_2' is a ContinuousRV, expected a rv id",
    ),
    "pmf": (
        {"rv_id": "rv_1", "op": "=", "a": 1},
        "1/3",
        {"rv_id": "rv_1", "op": "between", "a": 1},
        "'between' needs a and b",
    ),
    "cdf": (
        {"rv_id": "rv_1", "x": 0},
        "2/3",
        {"rv_id": "rv_1"},
        "invalid arguments for cdf: x: missing required argument",
    ),
    "expectation": (
        {"rv_id": "rv_1"},
        "-1/3",
        {"rv_id": "joint_1"},
        "'joint_1' is a Joint, expected a rv id",
    ),
    "variance": (
        {"rv_id": "rv_1"},
        "8/9",
        {},
        "invalid arguments for variance: rv_id: missing required argument",
    ),
    "std": (
        {"rv_id": "rv_1"},
        "2*sqrt(2)/3",
        {"rv_id": "nope"},
        "unknown id 'nope'; existing ids: ev_1, ev_2, joint_1, rv_1, rv_2, sim_1, space_1",
    ),
    "moment": (
        {"rv_id": "rv_1", "k": 2},
        "1",
        {"rv_id": "rv_1", "k": 0},
        "order k must be an integer >= 1, got 0",
    ),
    "sum_independent": (
        {"a": "rv_1", "b": "rv_1"},
        "3",
        {"a": "rv_1"},
        "invalid arguments for sum_independent: b: missing required argument",
    ),
    "product_independent": (
        {"a": "rv_1", "b": "rv_1"},
        "2",
        {"a": "rv_1", "b": "ev_1"},
        "'ev_1' is a Event, expected a rv id",
    ),
    "make_joint": (
        {"x_values": [0], "y_values": [0], "table": [[1]]},
        "1",
        {"x_values": [0], "y_values": [0], "table": [["1/2"]]},
        "table entries sum to 1/2, expected 1",
    ),
    "marginal": (
        {"joint_id": "joint_1", "variable": "X"},
        "2",
        {"joint_id": "joint_1", "variable": "Z"},
        "invalid arguments for marginal: variable: Input should be 'X' or 'Y'",
    ),
    "conditional_law": (
        {"joint_id": "joint_1", "variable": "X", "given_value": 2},
        "1/6",
        {"joint_id": "joint_1", "variable": "X", "given_value": 7},
        "Y = 7 is not a value of Y",
    ),
    "covariance": (
        {"joint_id": "joint_1"},
        "0",
        {"joint_id": "rv_1"},
        "'rv_1' is a DiscreteRV, expected a joint id",
    ),
    "correlation": (
        {"joint_id": "joint_1"},
        "0",
        {},
        "invalid arguments for correlation: joint_id: missing required argument",
    ),
    "joint_independent": (
        {"joint_id": "joint_1"},
        "false",
        {"joint_id": "x"},
        "unknown id 'x'; existing ids: ev_1, ev_2, joint_1, rv_1, rv_2, sim_1, space_1",
    ),
    "law_prob": (
        {"law": "poisson", "params": {"lam": 2}, "op": "=", "k": 0},
        "exp(-2)",
        {"law": "binomial", "params": {"n": 10, "p": "3/2"}, "op": "=", "k": 1},
        "p = 3/2 must be in [0, 1]",
    ),
    "law_moments": (
        {"law": "binomial", "params": {"n": 8100, "p": "1/3"}},
        "2700",
        {"law": "poisson", "params": {}},
        "missing parameter(s) ['lam']; expected ['lam']",
    ),
    "poisson_approx_binomial": (
        {"n": 40, "p": "0.03", "k": 2},
        None,
        {"n": 40, "p": 2, "k": 2},
        "p = 2 must be in [0, 1]",
    ),
    "law_to_rv": (
        {"law": "binomial", "params": {"n": 4, "p": "1/2"}},
        "5",
        {"law": "poisson", "params": {"lam": 1}},
        "P(1) has infinite support; use law_prob instead of a table",
    ),
    "make_density": (
        {"pieces": [{"expression": "3*x^2", "a": 0, "b": 1}]},
        "1",
        {"pieces": [{"expression": "x", "a": 0, "b": 1}]},
        "the integral of f is 1/2, expected 1",
    ),
    "find_constant": (
        {"pieces": [{"expression": "c/(1+x^2)", "a": "-oo", "b": "oo"}]},
        "1/pi",
        {"pieces": [{"expression": "c^2", "a": 0, "b": 1}]},
        "no unique constant: ∫ f = c**2",
    ),
    "prob_interval": (
        {"rv_id": "rv_2", "a": "1/2", "b": 1},
        "1/4",
        {"rv_id": "rv_2", "a": 1, "b": 0},
        "need a <= b, got a = 1 > b = 0",
    ),
    "cdf_continuous": (
        {"rv_id": "rv_2", "x": "1/2"},
        "3/4",
        {"rv_id": "rv_1", "x": 0},
        "'rv_1' is a DiscreteRV, expected a rv id",
    ),
    "quantile": (
        {"rv_id": "rv_2", "p": "3/4"},
        "1/2",
        {"rv_id": "rv_2", "p": 1},
        "p must be in (0, 1), got 1",
    ),
    "expectation_continuous": (
        {"rv_id": "rv_2"},
        "1/3",
        {"rv_id": "space_1"},
        "'space_1' is a Space, expected a rv id",
    ),
    "variance_continuous": (
        {"rv_id": "rv_2"},
        "1/18",
        {},
        "invalid arguments for variance_continuous: rv_id: missing required argument",
    ),
    "law_prob_continuous": (
        {"law": "uniform", "params": {"a": 0, "b": 30}, "op": "between", "a": 10, "b": 15},
        "1/6",
        {"law": "exponential", "params": {"lam": 0}, "op": "<=", "a": 1},
        "lam must be > 0, got 0",
    ),
    "law_moments_continuous": (
        {"law": "exponential", "params": {"lam": 4}},
        "1/4",
        {"law": "normal", "params": {"mu": 0}},
        "missing parameter(s) ['sigma']; expected ['mu', 'sigma']",
    ),
    "law_quantile_continuous": (
        {"law": "uniform", "params": {"a": 0, "b": 10}, "p": "0.3"},
        "3",
        {"law": "uniform", "params": {"a": 0, "b": 10}, "p": 2},
        "p must be in (0, 1), got 2",
    ),
    "standardize_normal": (
        {"x": 7, "mu": 6, "sigma": 2},
        "0.6915",
        {"x": 7, "mu": 6, "sigma": -2},
        "sigma (standard deviation) must be > 0, got -2",
    ),
    "exponential_memoryless": (
        {"lam": 2, "s": 5, "t": 1},
        "exp(-2)",
        {"lam": 2, "s": -1, "t": 1},
        "s and t must be >= 0",
    ),
    "normal_approx": (
        {"law": "binomial", "params": {"n": 100, "p": "1/2"}, "op": "<=", "k": 55},
        None,
        {
            "law": "binomial",
            "params": {"n": 100, "p": "1/2"},
            "op": "=",
            "k": 50,
            "continuity_correction": False,
        },
        "P(X = k) needs continuity_correction = true",
    ),
    "chebyshev_bound": (
        {"mean": 10, "variance": 4, "eps": 4},
        "1/4",
        {"mean": 0, "variance": 1},
        "give exactly one of eps (distance) or k (number of standard deviations)",
    ),
    "simulate": (
        {"law": "binomial", "params": {"n": 10, "p": "0.25"}, "op": ">=", "a": 3, "n": 1000},
        None,
        {"law": "binomial"},
        "give target_id, or law + params + op + a",
    ),
    "plot_distribution": (
        {"rv_id": "rv_1"},
        None,
        {"rv_id": "rv_1", "kind": "pdf"},
        "a discrete variable has a PMF, not a PDF: use kind 'pmf' or 'cdf'",
    ),
    "plot_tree": (
        {"stages": [{"label": "A", "p": "1/3"}, {"label": "B", "p": "2/3"}]},
        None,
        {"stages": [{"label": "A", "p": "1/3"}, {"label": "B", "p": "1/3"}]},
        "children of root have probabilities summing to 2/3, expected 1",
    ),
    "plot_venn": (
        {"sizes": {"A": 20, "B": 15, "A&B": 8}},
        None,
        {"sizes": {"A": 20, "B": 15, "A&B": 8}, "total": 10},
        "total 10 is smaller than the union 27",
    ),
    "plot_joint": (
        {"joint_id": "joint_1"},
        None,
        {"joint_id": "sim_1"},
        "'sim_1' is a Simulation, expected a joint id",
    ),
    "plot_convergence": (
        {"sim_id": "sim_1"},
        None,
        {"sim_id": "rv_1"},
        "'rv_1' is a DiscreteRV, expected a sim id",
    ),
    "search_course": (
        {"query": "loi binomiale"},
        None,
        {"query": "x", "k": 50},
        "k must be in 1..10, got 50",
    ),
}


def test_every_tool_has_a_case():
    assert set(CASES) == set(TOOLS)


@pytest.mark.parametrize("name", sorted(CASES))
def test_valid_call(name, ctx):
    args, expected, _, _ = CASES[name]
    ctx.search = lambda q, k: [{"id": "ch5-s11", "text": "loi binomiale"}][:k]
    r = call(name, args, ctx, allow_ui_only=True)
    assert not r["is_error"], r
    if expected is not None:
        assert r["exact"] == expected


@pytest.mark.parametrize("name", sorted(CASES))
def test_invalid_call_exact_message(name, ctx):
    _, _, bad, msg = CASES[name]
    ctx.search = lambda q, k: []
    r = call(name, bad, ctx, allow_ui_only=True)
    assert r == {"is_error": True, "error": msg}


def test_figures_written(ctx):
    r = call(
        "plot_distribution",
        {"law": "normal", "params": {"mu": 0, "sigma": 1}, "kind": "pdf", "shade": [-1, 1]},
        ctx,
    )
    assert r["figure"]["png"].endswith(".png") and r["figure"]["svg"].endswith(".svg")
    from pathlib import Path

    assert Path(r["figure"]["png"]).stat().st_size > 1000


def test_json_string_and_bad_json(ctx):
    assert call("factorial", '{"n": 4}', ctx)["exact"] == "24"
    r = call("factorial", "{n: 4}", ctx)
    assert r["is_error"] and r["error"].startswith("arguments for factorial are not valid JSON")
    assert call("factorial", "[1]", ctx)["error"] == "arguments for factorial must be a JSON object"
    assert call("factoria", {}, ctx)["error"] == "unknown tool 'factoria'; did you mean factorial?"
    assert (
        call("factorial", {"n": 4, "x": 1}, ctx)["error"]
        == "invalid arguments for factorial: x: unexpected argument; allowed: n"
    )


def test_search_course_hidden_in_experiment(ctx):
    assert (
        call("search_course", {"query": "x"}, ctx)["error"]
        == "tool 'search_course' is not available in this setting"
    )
    names = {t["function"]["name"] for t in openai_tools()}
    assert "search_course" not in names and len(names) == len(TOOLS) - 1


def test_openai_tool_format():
    for t in openai_tools(include_ui_only=True):
        assert t["type"] == "function"
        f = t["function"]
        assert set(f) == {"name", "description", "parameters"}
        p = f["parameters"]
        assert p["type"] == "object" and p.get("additionalProperties") is False
        assert "title" not in json.dumps(p).replace(
            '"title": {', ""
        )  # titles stripped (a field may be named title)
        json.dumps(t)


def test_language_switch(ctx):
    ctx.lang = "en"
    assert "without repetition" in call("arrangements", {"n": 6, "p": 3}, ctx)["steps"][0]


def test_created_objects_get_ids(ctx):
    r = call("make_rv", {"values": [0, 1], "probs": [0.5, 0.5]}, ctx)
    assert r["object_id"] == "rv_3" and r["law"] == {"0": "1/2", "1": "1/2"}
