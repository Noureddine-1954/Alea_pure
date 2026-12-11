import pytest
import sympy as sp

from alea.engine.rules import bayes, check_independence, conditional_prob, total_probability
from alea.engine.spaces import Card, eval_predicate, make_event, make_space, prob_event, set_op
from alea.engine.steps import EngineError

R = sp.Rational


def die2():
    return make_space("die", {"n": 2}).obj


def ev(space, pred, name="A"):
    return make_event(space, predicate=pred, name=name).obj


def test_paper_dice_event_sum7_is_one_sixth():
    S = die2()
    assert prob_event(ev(S, {"sum": {"op": "==", "value": 7}})).value == R(1, 6)


def test_ch2_s26_independence_two_dice():
    S = die2()
    A = ev(S, {"sum": {"op": "==", "value": 7}})
    B = ev(S, {"position": {"index": 0, "op": "==", "value": 4}}, "B")
    C = ev(S, {"position": {"index": 1, "op": "==", "value": 3}}, "C")
    pa, pb, pc = (prob_event(e).value for e in (A, B, C))
    assert (pa, pb, pc) == (R(1, 6), R(1, 6), R(1, 6))
    ab = prob_event(set_op("inter", A, B).obj).value
    assert ab == R(1, 36)
    assert check_independence(pa, pb, ab).value == sp.true
    bc = set_op("inter", B, C).obj
    abc = set_op("inter", A, bc).obj
    assert conditional_prob(prob_event(abc).value, prob_event(bc).value).value == 1


def test_ch2_s20_two_coins_at_least_one_heads():
    S = make_space("coins", {"n": 2, "labels": ["p", "f"]}).obj
    A = ev(S, {"contains": "p"})
    assert prob_event(A).value == R(3, 4)


def test_ch2_s28_urn_12_independence():
    S = make_space("custom", {"outcomes": list(range(1, 13))}).obj
    A = make_event(S, outcomes=[2, 4, 6, 8, 10, 12]).obj
    B = make_event(S, outcomes=[3, 6, 9, 12], name="B").obj
    pab = prob_event(set_op("inter", A, B).obj).value
    assert pab == R(1, 6)
    assert check_independence(prob_event(A).value, prob_event(B).value, pab).value == sp.true


def test_ch2_s32_conditional_cards():
    assert conditional_prob(R(1, 10), R(4, 10)).value == R(1, 4)


def test_ch2_s34_urn_without_replacement():
    S = make_space("urn", {"balls": {"N": 10, "B": 15}, "draws": 2, "replacement": False}).obj
    pred = {
        "and": [{"position": {"index": 0, "value": "N"}}, {"position": {"index": 1, "value": "B"}}]
    }
    assert prob_event(ev(S, pred)).value == R(1, 4)


def test_ch2_s39_bayes_bank():
    r = bayes([R(2, 10), R(8, 10)], [R(7, 10), R(15, 100)], 0)
    assert r.value == R(14, 26)
    assert abs(float(r.value) - 0.5384) < 1e-3


def test_ch2_s41_bayes_rabbits():
    assert bayes(["1/2", "1/2"], ["3/4", "1/2"], 0).value == R(3, 5)


def test_total_probability():
    assert total_probability(["0.3", "0.7"], ["0.1", "0.2"]).value == R(17, 100)


def test_biased_die():
    S = make_space("die", {"n": 1}, weights=["1/12", "1/12", "1/6", "1/6", "1/4", "1/4"]).obj
    assert prob_event(ev(S, {"sum": {"op": ">=", "value": 5}})).value == R(1, 2)


def test_biased_coin_two_tosses():
    S = make_space("coins", {"n": 2}, weights=["1/3", "2/3"]).obj
    assert prob_event(ev(S, {"count": {"of": "P", "op": "==", "value": 2}})).value == R(1, 9)


def test_cards_32_four_aces():
    S = make_space("cards", {"deck": 32, "draw": 2}).obj
    assert len(S) == 496
    assert prob_event(ev(S, {"count": {"of": 1, "op": "==", "value": 2}})).value == R(6, 496)


def test_cards_red_and_face():
    S = make_space("cards", {"deck": 52, "draw": 1}).obj
    assert prob_event(ev(S, {"contains": "red"})).value == R(1, 2)
    assert prob_event(ev(S, {"contains": "face"})).value == R(12, 52)
    assert prob_event(ev(S, {"contains": "H"})).value == R(1, 4)
    assert prob_event(ev(S, {"contains": "black"})).value == R(1, 2)
    assert prob_event(ev(S, {"contains": "AS"})).value == R(1, 52)
    assert str(Card(12, "S")) == "QS"


def test_urn_with_replacement_and_unordered():
    S = make_space("urn", {"balls": {"r": 3, "b": 2}, "draws": 2, "replacement": True}).obj
    assert prob_event(ev(S, {"count": {"of": "r", "op": "==", "value": 2}})).value == R(9, 25)
    U = make_space(
        "urn", {"balls": {"r": 3, "b": 2}, "draws": 2, "replacement": False, "ordered": False}
    ).obj
    assert len(U) == 10
    assert prob_event(ev(U, {"count": {"of": "r", "op": ">=", "value": 1}})).value == R(9, 10)


def test_set_ops_and_complement():
    S = die2()
    A = ev(S, {"sum": {"op": "<=", "value": 4}})
    B = ev(S, {"distinct": True}, "B")
    assert set_op("union", A, B).value == 32
    assert set_op("diff", A, B).value == 2
    assert set_op("complement", A).value == 30
    assert prob_event(set_op("complement", A).obj).value == R(5, 6)


@pytest.mark.parametrize(
    "pred,count",
    [
        ({"product": {"op": "==", "value": 6}}, 4),
        ({"max": {"op": "==", "value": 6}}, 11),
        ({"min": {"op": ">=", "value": 5}}, 4),
        ({"all_equal": True}, 6),
        ({"or": [{"sum": {"op": "==", "value": 2}}, {"sum": {"op": "==", "value": 12}}]}, 2),
        ({"not": {"sum": {"op": "!=", "value": 7}}}, 6),
        ({"sum": {"op": "in", "value": [7, 11]}}, 8),
        ({"count": {"of": 6, "op": ">=", "value": 1}}, 11),
    ],
)
def test_predicate_grammar(pred, count):
    assert make_event(die2(), predicate=pred).value == count


@pytest.mark.parametrize(
    "pred,msg",
    [
        ({"sum": {"op": "~", "value": 7}}, "unknown comparison"),
        ({"sum": {"op": "=="}}, "needs a 'value'"),
        ({"exec": "import os"}, "unknown predicate"),
        ({"sum": {}, "max": {}}, "exactly one key"),
        ({"position": {"index": 5, "value": 1}}, "position index"),
    ],
)
def test_predicate_errors(pred, msg):
    with pytest.raises(EngineError, match=msg):
        make_event(die2(), predicate=pred)


def test_sum_needs_numbers():
    S = make_space("coins", {"n": 2}).obj
    with pytest.raises(EngineError, match="numeric outcomes"):
        eval_predicate({"sum": {"op": "==", "value": 1}}, S.outcomes[0])


@pytest.mark.parametrize(
    "kind,params,weights,msg",
    [
        ("die", {"n": 1}, ["1/6"] * 5, "expected 6 weights"),
        ("die", {"n": 1}, ["1/6"] * 5 + ["1/3"], "weights sum to 7/6, expected 1"),
        ("die", {"n": 1}, ["-1/6"] + ["1/5"] * 5, "weights must be >= 0"),
        ("coins", {"n": 1}, ["-1", "2"], "weights must be >= 0"),
        ("die", {"n": 8}, None, "more than the limit"),
        ("urn", {"balls": {"r": 2}, "draws": 1}, None, "replacement"),
        ("urn", {}, None, "params.balls"),
        ("urn", {"balls": {"r": 2}, "draws": 3, "replacement": False}, None, "cannot draw 3"),
        (
            "urn",
            {"balls": {"r": 2}, "draws": 2, "replacement": True, "ordered": False},
            None,
            "must be ordered",
        ),
        ("cards", {"deck": 40}, None, "deck must be 32 or 52"),
        ("cards", {"deck": 32}, ["1"], "weights are not allowed"),
        ("custom", {}, None, "params.outcomes"),
        ("custom", {"outcomes": [1, 1]}, None, "distinct"),
        ("roulette", {}, None, "unknown kind"),
    ],
)
def test_space_errors(kind, params, weights, msg):
    with pytest.raises(EngineError, match=msg):
        make_space(kind, params, weights)


def test_event_errors():
    S = die2()
    with pytest.raises(EngineError, match="exactly one of"):
        make_event(S)
    with pytest.raises(EngineError, match="not in the space"):
        make_event(S, outcomes=[[7, 7]])
    T = die2()
    with pytest.raises(EngineError, match="different spaces"):
        set_op("union", ev(S, {"all_equal": True}), ev(T, {"all_equal": True}))
    with pytest.raises(EngineError, match="needs two events"):
        set_op("union", ev(S, {"all_equal": True}))
    with pytest.raises(EngineError, match="unknown op"):
        set_op("xor", ev(S, {"all_equal": True}), ev(S, {"all_equal": True}))


@pytest.mark.parametrize(
    "call,msg",
    [
        (lambda: conditional_prob("1/2", 0), "P\\(B\\) must be > 0"),
        (lambda: conditional_prob("1/2", "1/3"), "cannot exceed"),
        (lambda: conditional_prob("3/2", "1/3"), "must be in \\[0, 1\\]"),
        (lambda: total_probability(["1/2", "1/3"], ["1", "1"]), "priors sum to 5/6, expected 1"),
        (lambda: total_probability(["1"], ["1"]), "same number"),
        (lambda: bayes(["1/2", "1/2"], ["0", "0"]), "P\\(B\\) = 0"),
        (lambda: bayes(["1/2", "1/2"], ["1", "0"], 2), "target must be"),
        (lambda: check_independence("1/2", "1/3", "1/2"), "cannot exceed"),
        (lambda: conditional_prob("abc", "1/2"), "cannot read"),
    ],
)
def test_rules_errors(call, msg):
    with pytest.raises(EngineError, match=msg):
        call()


def test_not_independent():
    r = check_independence("1/2", "1/2", "1/3")
    assert r.value == sp.false and "not" in r.steps[0] or "pas" in r.steps[0]


@pytest.mark.parametrize("k", [2, 3, 4])
def test_property_complement_sums_to_one(k):
    S = make_space("die", {"n": 2, "faces": k}).obj
    A = ev(S, {"sum": {"op": ">=", "value": k}})
    assert prob_event(A).value + prob_event(set_op("complement", A).obj).value == 1
