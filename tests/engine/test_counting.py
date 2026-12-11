import pytest
import sympy as sp

from alea.engine.counting import (
    arrangements,
    combinations,
    factorial,
    inclusion_exclusion,
    multinomial,
    permutations,
)
from alea.engine.steps import EngineError, use_lang


# Golden examples from the course (slide ids)
@pytest.mark.parametrize(
    "slide,call,expected",
    [
        ("ch1-s28 parking 6x5x4", lambda: arrangements(6, 3), 120),
        ("ch1-s28 5 students 5!", lambda: factorial(5), 120),
        ("ch1-s33 A(9,4)", lambda: arrangements(9, 4), 3024),
        ("ch1-s34 A(26,10)", lambda: arrangements(26, 10), 19275223968000),
        ("ch1-s35 A(10,3)", lambda: arrangements(10, 3), 720),
        ("ch1-s38 9^4", lambda: arrangements(9, 4, repetition=True), 6561),
        ("ch1-s39 26^10", lambda: arrangements(26, 10, repetition=True), 26**10),
        ("ch1-s40 10^3", lambda: arrangements(10, 3, repetition=True), 1000),
        ("ch1-s44 Yasine 6!", lambda: permutations(6), 720),
        ("ch1-s45 3,4,5,0 4!", lambda: permutations(4), 24),
        ("ch1-s46 ABC", lambda: permutations(3), 6),
        ("ch1-s48 Yassine", lambda: permutations(counts=[1, 1, 2, 1, 1, 1]), 2520),
        ("ch1-s49 3,4,5,0,3", lambda: permutations(counts=[2, 1, 1, 1]), 60),
        ("ch1-s50 ABBBC", lambda: permutations(counts=[1, 3, 1]), 20),
        ("ch1-s51 ABBCC", lambda: permutations(counts=[1, 2, 2]), 30),
        ("ch1-s55 colours C(3,2)", lambda: combinations(3, 2), 3),
        ("ch1-s56 C(32,4)", lambda: combinations(32, 4), 35960),
        ("ch1-s57 loto C(49,6)", lambda: combinations(49, 6), 13983816),
        ("ch1-s58 C(4,3)", lambda: combinations(4, 3), 4),
        ("ch1-s60 rep C(4,2)", lambda: combinations(3, 2, repetition=True), 6),
        ("ch1-s61 rep 84", lambda: combinations(7, 3, repetition=True), 84),
        ("ch1-s62 (a+b+c)^3 terms", lambda: combinations(3, 3, repetition=True), 10),
        ("ch1-s18 power set", lambda: arrangements(2, 3, repetition=True), 8),
    ],
)
def test_course_golden(slide, call, expected):
    assert call().value == expected


def test_inclusion_exclusion_ch1_s15():
    assert inclusion_exclusion({"A": 20, "B": 15, "A&B": 8}).value == 27


def test_inclusion_exclusion_ch1_s22():
    assert inclusion_exclusion({"P": 24, "J": 18, "P&J": 10}).value == 32


def test_inclusion_exclusion_three_sets():
    r = inclusion_exclusion({"A": 10, "B": 8, "C": 6, "A&B": 3, "A&C": 2, "B&C": 1, "A&B&C": 1})
    assert r.value == 19


def test_inclusion_exclusion_probabilities():
    assert inclusion_exclusion({"A": "1/2", "B": "1/3", "A&B": "1/6"}).value == sp.Rational(2, 3)


def test_inclusion_exclusion_keys_any_order():
    assert inclusion_exclusion({"A": 20, "B": 15, "B&A": 8}).value == 27


@pytest.mark.parametrize(
    "sizes,msg",
    [
        ({"A": 3}, "need 2 or 3 sets"),
        ({"A": 3, "B": 2}, "missing size of A&B"),
        ({"A": 3, "B": 2, "A&B": 5}, "exceeds"),
        ({"A": -1, "B": 2, "A&B": 0}, "must be >= 0"),
        ({"A": 5, "B": 5, "C": 5, "A&B": 2, "A&C": 2, "B&C": 2, "A&B&C": 3}, "triple"),
    ],
)
def test_inclusion_exclusion_errors(sizes, msg):
    with pytest.raises(EngineError, match=msg):
        inclusion_exclusion(sizes)


def test_multinomial():
    assert multinomial(10, [5, 3, 2]).value == 2520


def test_multinomial_bad_sum():
    with pytest.raises(EngineError, match="parts sum to 9, expected n = 10"):
        multinomial(10, [5, 3, 1])


@pytest.mark.parametrize(
    "call,msg",
    [
        (lambda: arrangements(3, 5), "p must be <= n, got p = 5 > n = 3"),
        (lambda: combinations(3, 5), "p must be <= n"),
        (lambda: factorial(-1), "out of range"),
        (lambda: factorial(1001), "out of range"),
        (lambda: factorial(2.5), "must be an integer"),
        (lambda: factorial(True), "must be an integer"),
        (lambda: permutations(), "give n or counts"),
        (lambda: permutations(5, counts=[2, 2]), "counts sum to 4, expected n = 5"),
        (lambda: combinations(0, 2, repetition=True), "n must be >= 1"),
    ],
)
def test_counting_errors(call, msg):
    with pytest.raises(EngineError, match=msg):
        call()


def test_float_integer_accepted():
    assert factorial(5.0).value == 120


def test_steps_in_both_languages():
    with use_lang("fr"):
        fr = arrangements(6, 3).steps[0]
    with use_lang("en"):
        en = arrangements(6, 3).steps[0]
    assert "sans répétition" in fr and "without repetition" in en


def test_bad_lang():
    with pytest.raises(ValueError):
        with use_lang("de"):
            pass


@pytest.mark.parametrize("n", range(0, 12))
def test_property_combinations_symmetry_and_sum(n):
    assert sum(combinations(n, k).value for k in range(n + 1)) == 2**n
    for k in range(n + 1):
        assert combinations(n, k).value == combinations(n, n - k).value
        assert arrangements(n, k).value == combinations(n, k).value * factorial(k).value
