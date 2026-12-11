import math

import pytest
import sympy as sp
from scipy import stats

from alea.engine import continuous as c
from alea.engine import laws_continuous as lc
from alea.engine import laws_discrete as ld
from alea.engine import limits, simulate
from alea.engine.discrete import expectation, variance
from alea.engine.expr import parse
from alea.engine.spaces import make_event, make_space
from alea.engine.steps import EngineError, Result, decimal, exact, to_sympy

R = sp.Rational


def f(r: Result) -> float:
    return float(sp.N(r.value, 20))


# ---------- named discrete laws (chapter 5) ----------


def test_plan_qcm_binomial_at_least_3():
    r = ld.law_prob("binomial", {"n": 10, "p": "1/4"}, ">=", 3)
    assert math.isclose(f(r), 1 - stats.binom.cdf(2, 10, 0.25), rel_tol=1e-12)


def test_ch5_s14_binomial_moments():
    r = ld.law_moments("binomial", {"n": 8100, "p": "1/3"})
    assert r.extra["mean"] == 2700 and r.extra["variance"] == 1800


def test_ch5_s21_poisson_breakdowns():
    assert ld.law_prob("poisson", {"lam": 2}, "=", 0).value == sp.exp(-2)
    r = ld.law_prob("poisson", {"lam": 2}, ">=", 2)
    assert sp.simplify(r.value - (1 - 3 * sp.exp(-2))) == 0


def test_ch5_s23_poisson_approx():
    r = ld.poisson_approx_binomial(40, "0.03", 2)
    assert round(f(r), 4) == 0.2169
    assert round(float(r.extra["binomial_exact"]), 4) == 0.2206
    assert r.warnings == []
    assert ld.poisson_approx_binomial(10, "0.5", 2).warnings


def test_ch5_s29_geometric():
    assert round(f(ld.law_prob("geometric", {"p": "1/100"}, "=", 31)), 4) == 0.0074
    r = ld.law_prob("geometric", {"p": "1/100"}, "<=", 50)
    assert r.value == 1 - R(99, 100) ** 50
    assert round(f(r), 3) == 0.395


def test_ch5_s30_geometric_memoryless():
    p, n, k = R(1, 5), 3, 2
    num = ld.law_prob("geometric", {"p": p}, "=", n + k).value
    den = ld.law_prob("geometric", {"p": p}, ">", n).value
    assert sp.simplify(num / den - ld.law_prob("geometric", {"p": p}, "=", k).value) == 0


def test_ch5_s34_hypergeometric():
    r = ld.law_prob("hypergeometric", {"N": 1000, "n": 10, "M": 50}, "=", 6)
    assert math.isclose(f(r), stats.hypergeom.pmf(6, 1000, 50, 10), rel_tol=1e-9)


def test_ch5_s35_table_moments():
    assert ld.law_moments("geometric", {"p": "1/4"}).extra["variance"] == 12
    assert ld.law_moments("uniform_discrete", {"n": 6}).extra["mean"] == R(7, 2)
    assert ld.law_moments("uniform_discrete", {"n": 6}).extra["variance"] == R(35, 12)
    assert ld.law_moments("bernoulli", {"p": "0.3"}).extra["variance"] == R(21, 100)
    assert ld.law_moments("poisson", {"lam": 3}).extra["variance"] == 3
    h = ld.law_moments("hypergeometric", {"N": 20, "n": 5, "M": 8}).extra
    assert h["mean"] == 2 and h["variance"] == R(5 * 8 * 12 * 15, 20 * 20 * 19)


@pytest.mark.parametrize(
    "law,params,op,k,k2,ref",
    [
        ("binomial", {"n": 12, "p": "0.3"}, "<=", 4, None, stats.binom.cdf(4, 12, 0.3)),
        ("binomial", {"n": 12, "p": "0.3"}, "<", 4, None, stats.binom.cdf(3, 12, 0.3)),
        ("binomial", {"n": 12, "p": "0.3"}, ">", 4, None, stats.binom.sf(4, 12, 0.3)),
        (
            "binomial",
            {"n": 12, "p": "0.3"},
            "between",
            2,
            5,
            stats.binom.cdf(5, 12, 0.3) - stats.binom.cdf(1, 12, 0.3),
        ),
        ("poisson", {"lam": "1.5"}, "<=", 3, None, stats.poisson.cdf(3, 1.5)),
        ("poisson", {"lam": "1.5"}, ">", 3, None, stats.poisson.sf(3, 1.5)),
        ("geometric", {"p": "0.2"}, ">=", 4, None, stats.geom.sf(3, 0.2)),
        (
            "geometric",
            {"p": "0.2"},
            "between",
            2,
            4,
            stats.geom.cdf(4, 0.2) - stats.geom.cdf(1, 0.2),
        ),
        (
            "hypergeometric",
            {"N": 30, "n": 6, "M": 10},
            ">=",
            2,
            None,
            stats.hypergeom.sf(1, 30, 10, 6),
        ),
        ("uniform_discrete", {"a": 3, "b": 9}, "<=", 5, None, 3 / 7),
        ("bernoulli", {"p": "0.7"}, "=", 1, None, 0.7),
        ("binomial", {"n": 5, "p": "0.5"}, "<=", "2.5", None, stats.binom.cdf(2, 5, 0.5)),
        ("binomial", {"n": 5, "p": "0.5"}, ">", "2.5", None, stats.binom.sf(2, 5, 0.5)),
        ("binomial", {"n": 5, "p": "0.5"}, "=", "2.5", None, 0.0),
        ("binomial", {"n": 5, "p": "0.5"}, "=", 9, None, 0.0),
    ],
)
def test_discrete_laws_against_scipy(law, params, op, k, k2, ref):
    assert math.isclose(f(ld.law_prob(law, params, op, k, k2)), ref, rel_tol=1e-9, abs_tol=1e-15)


@pytest.mark.parametrize(
    "law,params,msg",
    [
        ("binomial", {"n": 10}, "missing parameter"),
        ("binomial", {"n": 10, "p": "1.5"}, "must be in \\[0, 1\\]"),
        ("binomial", {"n": "2.5", "p": "0.5"}, "integer >= 1"),
        ("geometric", {"p": 0}, "p must be > 0"),
        ("hypergeometric", {"N": 10, "n": 12, "M": 3}, "n <= N"),
        ("poisson", {"lam": -1}, "lam must be > 0"),
        ("uniform_discrete", {"a": 5, "b": 2}, "a <= b"),
        ("pascal", {}, "unknown law"),
    ],
)
def test_discrete_law_errors(law, params, msg):
    with pytest.raises(EngineError, match=msg):
        ld.law_prob(law, params, "=", 1)


def test_discrete_query_errors():
    with pytest.raises(EngineError, match="needs k and k2"):
        ld.law_prob("binomial", {"n": 3, "p": "0.5"}, "between", 1)
    with pytest.raises(EngineError, match="k <= k2"):
        ld.law_prob("binomial", {"n": 3, "p": "0.5"}, "between", 2, 1)
    with pytest.raises(EngineError, match="unknown query"):
        ld.law_prob("binomial", {"n": 3, "p": "0.5"}, "~", 1)
    with pytest.raises(EngineError, match="infinite support"):
        ld.make_law("poisson", {"lam": 1}).to_rv()


def test_law_to_rv_matches_moments():
    X = ld.make_law("binomial", {"n": 6, "p": "1/3"}).to_rv()
    assert expectation(X).value == 2 and variance(X).value == R(4, 3)


@pytest.mark.parametrize("n,p", [(1, "0.5"), (7, "0.2"), (15, "2/3")])
def test_property_binomial_pmf_sums_to_one(n, p):
    L = ld.make_law("binomial", {"n": n, "p": p})
    assert sp.nsimplify(sum(L.pmf(k) for k in range(n + 1))) == 1


# ---------- continuous variables (chapter 6) ----------


def test_ch6_s7_find_constant_cauchy():
    r = c.find_constant([{"expression": "c/(1+x^2)", "a": "-oo", "b": "oo"}])
    assert r.value == 1 / sp.pi


def test_ch6_s14_cos_density_cdf():
    X = c.make_density([{"expression": "cos(x)", "a": 0, "b": "pi/2"}]).obj
    assert c.cdf_continuous(X, "pi/6").value == R(1, 2)
    assert c.cdf_continuous(X, 5).value == 1
    assert c.cdf_continuous(X, -1).value == 0


def test_ch6_s23_linear_density():
    X = c.make_density([{"expression": "-2*x + 2", "a": 0, "b": 1}]).obj
    assert 1 - c.cdf_continuous(X, "1/2").value == R(1, 4)
    assert c.prob_interval(X, "1/2", 1).value == R(1, 4)
    assert c.expectation_continuous(X).value == R(1, 3)
    assert c.variance_continuous(X).value == R(1, 18)
    assert sp.simplify(c.quantile(X, "3/4").value - R(1, 2)) == 0


def test_ch6_s29_exponential_negative_side():
    X = c.make_density([{"expression": "exp(x)", "a": "-oo", "b": 0}]).obj
    assert c.expectation_continuous(X).value == -1


def test_piecewise_triangle_density():
    X = c.make_density(
        [{"expression": "x", "a": 0, "b": 1}, {"expression": "2 - x", "a": 1, "b": 2}]
    ).obj
    assert c.expectation_continuous(X).value == 1
    assert c.variance_continuous(X).value == R(1, 6)
    assert sp.simplify(c.quantile(X, "1/2").value - 1) == 0
    assert c.prob_interval(X, "1/2", "3/2").value == R(3, 4)


def test_ch6_s65_cauchy_no_expectation():
    X = c.make_density([{"expression": "1/(pi*(1+x^2))", "a": "-oo", "b": "oo"}]).obj
    with pytest.raises(EngineError, match="does not exist"):
        c.expectation_continuous(X)


@pytest.mark.parametrize(
    "pieces,msg",
    [
        ([{"expression": "x", "a": 0, "b": 1}], "integral of f is 1/2, expected 1"),
        ([{"expression": "x - 1", "a": 0, "b": 2}], "negative values"),
        ([{"expression": "1", "a": 0, "b": "oo"}], "diverges"),
        ([{"expression": "1", "a": 1, "b": 0}], "need a < b"),
        ([{"expression": "x", "a": 0, "b": 2}, {"expression": "x", "a": 1, "b": 3}], "overlap"),
        ([], "at least one piece"),
        ([{"expression": "x"}], "expression, a and b"),
        ([{"expression": "y*x", "a": 0, "b": 1}], "unknown name"),
    ],
)
def test_density_errors(pieces, msg):
    with pytest.raises(EngineError, match=msg):
        c.make_density(pieces)


def test_density_query_errors():
    X = c.make_density([{"expression": "1", "a": 0, "b": 1}]).obj
    with pytest.raises(EngineError, match="need a <= b"):
        c.prob_interval(X, 1, 0)
    with pytest.raises(EngineError, match="p must be in \\(0, 1\\)"):
        c.quantile(X, 1)
    with pytest.raises(EngineError, match="no unique constant"):
        c.find_constant([{"expression": "c^2", "a": 0, "b": 1}])
    with pytest.raises(EngineError, match="negative somewhere"):
        c.find_constant([{"expression": "c*(x - 1/2)", "a": 0, "b": 2}])


# ---------- named continuous laws ----------


@pytest.mark.parametrize(
    "law,params,op,a,b,ref",
    [
        ("uniform", {"a": 0, "b": 30}, "between", 10, 15, 1 / 6),
        ("exponential", {"lam": "0.5"}, ">", 3, None, math.exp(-1.5)),
        ("normal", {"mu": 6, "sigma": 2}, "<=", 7, None, stats.norm.cdf(0.5)),
        (
            "normal",
            {"mu": 0, "sigma": 1},
            "between",
            -1.96,
            1.96,
            stats.norm.cdf(1.96) - stats.norm.cdf(-1.96),
        ),
        ("normal", {"mu": 100, "sigma": 15}, ">=", 130, None, stats.norm.sf(2)),
        ("gamma", {"a": 3, "lam": 2}, "<=", 1, None, stats.gamma.cdf(1, 3, scale=0.5)),
        ("gamma", {"a": "2.5", "lam": 1}, "<=", 2, None, stats.gamma.cdf(2, 2.5)),
        ("chi2", {"n": 4}, "<=", 3, None, stats.chi2.cdf(3, 4)),
        ("chi2", {"n": 3}, ">", 2, None, stats.chi2.sf(2, 3)),
        ("student", {"n": 5}, "<=", "2.015", None, stats.t.cdf(2.015, 5)),
        ("exponential", {"lam": 1}, "=", 1, None, 0.0),
    ],
)
def test_continuous_laws_against_scipy(law, params, op, a, b, ref):
    assert math.isclose(
        f(lc.law_prob_continuous(law, params, op, a, b)), ref, rel_tol=1e-9, abs_tol=1e-12
    )


def test_ch6_s35_bus_uniform():
    r1 = lc.law_prob_continuous("uniform", {"a": 0, "b": 30}, "between", 10, 15).value
    r2 = lc.law_prob_continuous("uniform", {"a": 0, "b": 30}, "between", 25, 30).value
    assert r1 + r2 == R(1, 3)


def test_ch6_s48_standardize():
    r = lc.standardize_normal(7, 6, 2)
    assert r.extra["z"] == R(1, 2) and r.exact == "0.6915"


def test_ch6_s46_table_values():
    assert lc.standardize_normal("1.73", 0, 1).exact == "0.9582"
    assert lc.standardize_normal("1.96", 0, 1).exact == "0.975"
    assert lc.standardize_normal("-1.54", 0, 1).exact == "0.0618"


@pytest.mark.parametrize(
    "law,params,mean,var",
    [
        ("uniform", {"a": 2, "b": 8}, 5, 3),
        ("exponential", {"lam": 4}, R(1, 4), R(1, 16)),
        ("normal", {"mu": 3, "sigma": 2}, 3, 4),
        ("gamma", {"a": 3, "lam": 2}, R(3, 2), R(3, 4)),
        ("chi2", {"n": 7}, 7, 14),
        ("student", {"n": 6}, 0, R(3, 2)),
    ],
)
def test_ch6_continuous_moments(law, params, mean, var):
    r = lc.law_moments_continuous(law, params)
    assert r.extra["mean"] == mean and r.extra["variance"] == var


def test_quantiles():
    assert math.isclose(
        f(lc.law_quantile_continuous("normal", {"mu": 0, "sigma": 1}, "0.975")),
        1.959964,
        rel_tol=1e-6,
    )
    assert lc.law_quantile_continuous("uniform", {"a": 0, "b": 10}, "0.3").value == 3
    assert math.isclose(
        f(lc.law_quantile_continuous("exponential", {"lam": 2}, "0.5")), math.log(2) / 2
    )
    assert math.isclose(
        f(lc.law_quantile_continuous("student", {"n": 10}, "0.95")),
        stats.t.ppf(0.95, 10),
        rel_tol=1e-9,
    )
    with pytest.raises(EngineError, match="p must be in"):
        lc.law_quantile_continuous("normal", {"mu": 0, "sigma": 1}, 0)


def test_exponential_memoryless():
    assert lc.memoryless_check(2, 5, 1).value == sp.exp(-2)
    with pytest.raises(EngineError, match="s and t must be >= 0"):
        lc.memoryless_check(2, -1, 1)


@pytest.mark.parametrize(
    "law,params,msg",
    [
        ("uniform", {"a": 3, "b": 1}, "a < b"),
        ("exponential", {"lam": 0}, "lam must be > 0"),
        ("normal", {"mu": 0, "sigma": -1}, "sigma"),
        ("normal", {"mu": 0}, "missing parameter"),
        ("chi2", {"n": "1.5"}, "degrees of freedom"),
        ("student", {"n": 0}, "degrees of freedom"),
        ("weibull", {}, "unknown law"),
    ],
)
def test_continuous_law_errors(law, params, msg):
    with pytest.raises(EngineError, match=msg):
        lc.law_prob_continuous(law, params, "<=", 1)


def test_continuous_query_errors():
    with pytest.raises(EngineError, match="needs a and b"):
        lc.law_prob_continuous("normal", {"mu": 0, "sigma": 1}, "between", 1)
    with pytest.raises(EngineError, match="need a <= b"):
        lc.law_prob_continuous("normal", {"mu": 0, "sigma": 1}, "between", 1, 0)
    with pytest.raises(EngineError, match="unknown query"):
        lc.law_prob_continuous("normal", {"mu": 0, "sigma": 1}, "~", 1)


def test_law_rv_density_integrates_to_one():
    for law, params in [
        ("exponential", {"lam": 3}),
        ("uniform", {"a": 1, "b": 4}),
        ("gamma", {"a": 2, "lam": 1}),
    ]:
        X = lc.make_claw(law, params).to_rv()
        assert X.integral(sp.Integer(1)) == 1


# ---------- limits ----------


def test_normal_approx_binomial_with_cc():
    r = limits.normal_approx("binomial", {"n": 100, "p": "1/2"}, "<=", 55)
    assert math.isclose(f(r), stats.norm.cdf(1.1), rel_tol=1e-9)
    assert r.warnings == []


@pytest.mark.parametrize(
    "op,k,k2,cc,ref",
    [
        (">=", 60, None, True, stats.norm.sf((59.5 - 50) / 5)),
        (">", 60, None, True, stats.norm.sf((60.5 - 50) / 5)),
        ("<", 45, None, True, stats.norm.cdf((44.5 - 50) / 5)),
        ("=", 50, None, True, stats.norm.cdf(0.1) - stats.norm.cdf(-0.1)),
        ("between", 45, 55, True, stats.norm.cdf(1.1) - stats.norm.cdf(-1.1)),
        ("<=", 55, None, False, stats.norm.cdf(1)),
    ],
)
def test_normal_approx_queries(op, k, k2, cc, ref):
    r = limits.normal_approx("binomial", {"n": 100, "p": "1/2"}, op, k, k2, cc)
    assert math.isclose(f(r), ref, rel_tol=1e-9)


def test_normal_approx_poisson_and_warnings():
    r = limits.normal_approx("poisson", {"lam": 25}, "<=", 30)
    assert math.isclose(f(r), stats.norm.cdf(5.5 / 5), rel_tol=1e-9)
    assert limits.normal_approx("binomial", {"n": 10, "p": "0.1"}, "<=", 1).warnings
    assert limits.normal_approx("poisson", {"lam": 4}, "<=", 1).warnings


@pytest.mark.parametrize(
    "law,params,op,msg",
    [
        ("geometric", {"p": "0.5"}, "<=", "supports binomial and poisson"),
        ("binomial", {"n": 10, "p": 2}, "<=", "integer n >= 1"),
        ("binomial", {"n": 10, "p": 0}, "<=", "variance is 0"),
        ("poisson", {"lam": 0}, "<=", "lam > 0"),
        ("binomial", {"n": 10, "p": "0.5"}, "~", "unknown query"),
    ],
)
def test_normal_approx_errors(law, params, op, msg):
    with pytest.raises(EngineError, match=msg):
        limits.normal_approx(law, params, op, 3)


def test_normal_approx_equal_needs_cc():
    with pytest.raises(EngineError, match="continuity_correction"):
        limits.normal_approx(
            "binomial", {"n": 100, "p": "0.5"}, "=", 50, continuity_correction=False
        )


def test_chebyshev():
    assert limits.chebyshev_bound(10, 4, eps=4).value == R(1, 4)
    assert limits.chebyshev_bound(10, 4, k=2).value == R(1, 4)
    assert limits.chebyshev_bound(10, 4, eps=1).value == 1
    with pytest.raises(EngineError, match="exactly one of"):
        limits.chebyshev_bound(0, 1)
    with pytest.raises(EngineError, match="variance must be >= 0"):
        limits.chebyshev_bound(0, -1, eps=1)
    with pytest.raises(EngineError, match="eps must be > 0"):
        limits.chebyshev_bound(0, 1, eps=0)


# ---------- simulation ----------


def test_simulate_event_close_to_exact():
    S = make_space("die", {"n": 2}).obj
    A = make_event(S, predicate={"sum": {"op": "==", "value": 7}}).obj
    r = simulate.simulate_event(A, 200000, seed=1)
    assert abs(f(r) - 1 / 6) < 4 * math.sqrt((1 / 6) * (5 / 6) / 200000)
    assert r.obj.checkpoints[-1] == 200000 and len(r.obj.running) == len(r.obj.checkpoints)


def test_simulate_weighted_event_and_rv():
    S = make_space("coins", {"n": 1}, weights=["0.2", "0.8"]).obj
    A = make_event(S, predicate={"contains": "P"}).obj
    assert abs(f(simulate.simulate_event(A, 100000, 3)) - 0.2) < 0.01
    from alea.engine.discrete import make_rv

    X = make_rv([0, 10], ["0.5", "0.5"]).obj
    r = simulate.simulate_rv(X, 100000, 2)
    assert abs(f(r) - 5) < 0.1 and r.extra["exact_value"] == 5


@pytest.mark.parametrize(
    "law,params,op,a,b",
    [
        ("binomial", {"n": 10, "p": "0.25"}, ">=", 3, None),
        ("poisson", {"lam": 2}, "<=", 1, None),
        ("geometric", {"p": "0.3"}, ">", 2, None),
        ("hypergeometric", {"N": 20, "n": 5, "M": 8}, "=", 2, None),
        ("uniform_discrete", {"a": 1, "b": 6}, "<", 3, None),
        ("bernoulli", {"p": "0.4"}, "=", 1, None),
        ("normal", {"mu": 0, "sigma": 1}, "between", -1, 1),
        ("exponential", {"lam": 1}, ">", 1, None),
        ("uniform", {"a": 0, "b": 2}, "<=", "0.5", None),
    ],
)
def test_simulate_law_within_4_se(law, params, op, a, b):
    n = 200000
    r = simulate.simulate_law(law, params, op, a, n, seed=7, b=b)
    p = float(sp.N(r.extra["exact_value"]))
    assert abs(f(r) - p) <= 4 * math.sqrt(p * (1 - p) / n) + 1e-9


def test_simulate_errors():
    with pytest.raises(EngineError, match="n must be an integer in 1"):
        simulate.simulate_law("poisson", {"lam": 1}, "=", 1, 10**7)
    with pytest.raises(EngineError, match="cannot simulate"):
        simulate.simulate_law("student", {"n": 3}, "<=", 1, 10)
    with pytest.raises(EngineError, match="seed must be an integer"):
        simulate.simulate_law("poisson", {"lam": 1}, "=", 1, 10, seed="a")


# ---------- helpers ----------


def test_expr_whitelist():
    assert parse("2x + 1") == 2 * sp.Symbol("x", real=True) + 1
    for bad in ["__import__('os')", "x; import os", "lambda: 1", "x" * 400, "", "os.system(1)"]:
        with pytest.raises(EngineError):
            parse(bad)


def test_to_sympy_and_format():
    assert to_sympy("0,25") == R(1, 4)
    assert to_sympy(0.1) == R(1, 10)
    assert to_sympy("sqrt(2)") == sp.sqrt(2)
    for bad in ["abc", True, None, [1]]:
        with pytest.raises(EngineError):
            to_sympy(bad)
    assert decimal(R(1, 3)) == "0.333333" and exact(R(1, 3)) == "1/3"
    assert decimal(sp.true) == "true" and exact(True) == "true"
    assert (
        Result(R(1, 2), ["s"], object_id="rv_1", warnings=["w"], extra={"k": R(1, 3)}).to_dict()[
            "k"
        ]
        == "1/3"
    )
