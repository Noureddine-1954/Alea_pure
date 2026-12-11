import pytest
import sympy as sp

from alea.engine import discrete as d
from alea.engine import joint as j
from alea.engine.spaces import make_event, make_space, prob_event
from alea.engine.steps import EngineError

R = sp.Rational


def test_paper_dice_example():
    """Paper / ch3-s10, ch3-s15: bet 1, win if 5 or 6. P(A)=1/3, E(G)=-1/3, Var(G)=8/9."""
    S = make_space("die").obj
    A = make_event(S, predicate={"sum": {"op": ">=", "value": 5}}).obj
    assert prob_event(A).value == R(1, 3)
    G = d.make_rv([-1, 1], ["2/3", "1/3"], "G").obj
    assert d.expectation(G).value == R(-1, 3)
    assert d.variance(G).value == R(8, 9)


def test_ch4_s6_law_of_sup():
    S = make_space("die").obj
    Z = d.rv_from_space(S, "max(x1, 6 - x1)", "Z").obj
    assert Z.law == {3: R(1, 6), 4: R(2, 6), 5: R(2, 6), 6: R(1, 6)}


def test_ch4_s8_two_coins_number_of_faces():
    S = make_space("coins", {"n": 2}).obj
    X = d.rv_from_space(S, "count:F").obj
    assert X.law == {0: R(1, 4), 1: R(1, 2), 2: R(1, 4)}
    assert d.cdf(X, "1.5").value == R(3, 4)  # ch4-s11


def test_ch4_s12_cdf_and_s17_expectation():
    X = d.make_rv([1, 2, 3], ["1/2", "1/3", "1/6"]).obj
    assert [d.cdf(X, t).value for t in (0, 1, 2, 3)] == [0, R(1, 2), R(5, 6), 1]
    assert d.expectation(X).value == R(5, 3)


def test_ch4_s15_function_of_rv():
    X = d.make_rv([-2, -1, 0, 1, 2], ["0.1", "0.1", "0.3", "0.2", "0.3"]).obj
    Y = d.rv_from_function(X, "x^2 + 1").obj
    assert Y.law == {1: R(3, 10), 2: R(3, 10), 5: R(2, 5)}


def test_ch4_s23_moments():
    X = d.make_rv([0, 1], ["3/10", "7/10"]).obj
    Y = d.make_rv([0, 1, 2], ["1/3", "1/2", "1/6"]).obj
    assert d.variance(X).value == R(21, 100)
    assert d.expectation(Y).value == R(5, 6)
    assert d.moment(Y, 2).value == R(7, 6)
    assert d.variance(Y).value == R(17, 36)


def test_ch4_s38_sum_and_s40_product_of_two_draws():
    X1 = d.make_rv([1, 2, 3, 4], ["1/4"] * 4, "X1").obj
    S = d.sum_independent(X1, X1).obj
    assert S.law[5] == R(4, 16) and S.law[2] == R(1, 16)
    P = d.product_independent(X1, X1).obj
    assert P.law[4] == R(3, 16) and len(P.law) == 9


def test_sum_of_two_dice_from_space():
    S = make_space("die", {"n": 2}).obj
    T = d.rv_from_space(S, "sum").obj
    assert T.law[7] == R(1, 6) and d.expectation(T).value == 7
    assert d.pmf(T, "between", 2, 4).value == R(6, 36)
    assert d.pmf(T, ">", 10).value == R(3, 36)
    assert d.pmf(T, "<", 3).value == R(1, 36)


def test_central_moment_and_std():
    X = d.make_rv([0, 2], ["1/2", "1/2"]).obj
    assert d.moment(X, 2, central=True).value == 1
    assert d.moment(X, 1, central=True).value == 0
    assert d.std(X).value == 1


@pytest.mark.parametrize(
    "call,msg",
    [
        (lambda: d.make_rv([1, 2], ["1/2"]), "same length"),
        (lambda: d.make_rv([], []), "must not be empty"),
        (lambda: d.make_rv([1, 1], ["1/2", "1/2"]), "distinct"),
        (lambda: d.make_rv([1, 2], ["1/2", "1/3"]), "probs sum to 5/6, expected 1"),
        (lambda: d.make_rv([1, 2], ["3/2", "-1/2"]), "in \\[0, 1\\]"),
        (lambda: d.moment(d.make_rv([1], [1]).obj, 0), "order k"),
        (lambda: d.pmf(d.make_rv([1], [1]).obj, "between", 1), "needs a and b"),
        (lambda: d.pmf(d.make_rv([1], [1]).obj, "between", 2, 1), "need a <= b"),
        (lambda: d.pmf(d.make_rv([1], [1]).obj, "~", 1), "unknown query"),
        (lambda: d.rv_from_function(d.make_rv([-1], [1]).obj, "sqrt(x)"), "not real"),
        (
            lambda: d.rv_from_function(d.make_rv([1], [1]).obj, "__import__('os')"),
            "forbidden|unknown",
        ),
        (lambda: d.rv_from_function(d.make_rv([1], [1]).obj, "open(x)"), "unknown name"),
        (lambda: d.rv_from_space(make_space("coins").obj, "sum"), "numeric outcomes"),
    ],
)
def test_discrete_errors(call, msg):
    with pytest.raises(EngineError, match=msg):
        call()


def ch4_s43():
    return j.make_joint([0, 1], [0, 1, 2], [["1/20", "1/4", 0], ["17/60", "1/4", "1/6"]]).obj


def test_ch4_s43_s45_cov_zero_not_independent():
    J = ch4_s43()
    assert j.covariance(J).value == 0
    assert j.joint_independent(J).value == sp.false
    assert j.marginal(J, "X").obj.law == {0: R(3, 10), 1: R(7, 10)}
    assert j.marginal(J, "Y").obj.law == {0: R(1, 3), 1: R(1, 2), 2: R(1, 6)}


def test_ch4_s27_s34_conditional_law():
    xs, ys = [1, 2, 3, 4], [-3, -2, -1, 0, 1, 2, 3]
    table = [["1/16" if (x - y) in xs else 0 for y in ys] for x in xs]
    J = j.make_joint(xs, ys, table).obj
    c = j.conditional_law(J, "X", -2)
    assert c.value == R(2, 16)
    assert c.obj.law == {1: R(1, 2), 2: R(1, 2), 3: 0, 4: 0}
    assert j.conditional_law(J, "Y", 1).obj.law[0] == R(1, 4)


def test_independent_joint_and_correlation():
    J = j.make_joint([0, 1], [0, 1], [["1/4", "1/4"], ["1/4", "1/4"]]).obj
    assert j.joint_independent(J).value == sp.true
    assert j.correlation(J).value == 0
    K = j.make_joint([0, 1], [0, 1], [["1/2", 0], [0, "1/2"]]).obj
    assert j.correlation(K).value == 1


@pytest.mark.parametrize(
    "call,msg",
    [
        (lambda: j.make_joint([0, 0], [1], [["1/2"], ["1/2"]]), "distinct"),
        (lambda: j.make_joint([0], [1, 2], [["1"]]), "rows of 2"),
        (lambda: j.make_joint([0], [1], [["1/2"]]), "sum to 1/2, expected 1"),
        (lambda: j.make_joint([0], [1, 2], [["2", "-1"]]), "in \\[0, 1\\]"),
        (lambda: j.marginal(ch4_s43(), "Z"), "'X' or 'Y'"),
        (lambda: j.conditional_law(ch4_s43(), "X", 7), "not a value of Y"),
        (lambda: j.conditional_law(ch4_s43(), "Y", 7), "not a value of X"),
        (lambda: j.conditional_law(ch4_s43(), "Z", 0), "'X' or 'Y'"),
        (lambda: j.correlation(j.make_joint([0], [0, 1], [["1/2", "1/2"]]).obj), "variance is 0"),
    ],
)
def test_joint_errors(call, msg):
    with pytest.raises(EngineError, match=msg):
        call()


def test_conditional_on_zero_prob():
    J = j.make_joint([0, 1], [0, 1], [["1/2", 0], ["1/2", 0]]).obj
    with pytest.raises(EngineError, match="cannot condition"):
        j.conditional_law(J, "X", 1)


@pytest.mark.parametrize("n", [2, 3, 5, 8])
def test_property_variance_nonnegative_and_pmf_sums_to_one(n):
    X = d.make_rv(list(range(n)), [R(1, n)] * n).obj
    assert d.variance(X).value >= 0
    assert sum(X.law.values()) == 1
    assert d.variance(X).value == R(n * n - 1, 12)


def test_property_linearity():
    X = d.make_rv([0, 1, 4], ["1/5", "2/5", "2/5"]).obj
    Y = d.rv_from_function(X, "3*x - 2").obj
    assert d.expectation(Y).value == 3 * d.expectation(X).value - 2
    assert d.variance(Y).value == 9 * d.variance(X).value
