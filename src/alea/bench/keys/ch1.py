"""Chapter 1 keys: closed forms; checks by brute-force enumeration (itertools)."""

from itertools import combinations, permutations, product
from math import comb, factorial, lcm, perm

from alea.bench.keys import exact, key


@key("ch1-set-ops")
def _():
    # U = {1..n}, A = multiples of a, B = multiples of b; |A \ B| or |complement(A ∪ B)|
    def k(p):
        n, a, b = p["n"], p["a"], p["b"]
        both = n // lcm(a, b)
        return str(n // a - both) if p["q"] == "A-B" else str(n - (n // a + n // b - both))

    def c(p, n_, rng):
        U = set(range(1, p["n"] + 1))
        A = {x for x in U if x % p["a"] == 0}
        B = {x for x in U if x % p["b"] == 0}
        return exact(len(A - B) if p["q"] == "A-B" else len(U - (A | B)))

    return k, c


@key("ch1-incl-excl-2")
def _():
    def k(p):
        return str(p["N"] - (p["a"] + p["b"] - p["ab"]))

    def c(p, n_, rng):  # build explicit people
        people = (
            [("A", "B")] * p["ab"] + [("A",)] * (p["a"] - p["ab"]) + [("B",)] * (p["b"] - p["ab"])
        )
        return exact(p["N"] - len(people))

    return k, c


@key("ch1-incl-excl-3")
def _():
    def k(p):
        s = p["sizes"]
        return str(s["A"] + s["B"] + s["C"] - s["A&B"] - s["A&C"] - s["B&C"] + s["A&B&C"])

    def c(p, n_, rng):  # region by region
        s = p["sizes"]
        t = s["A&B&C"]
        ab, ac, bc = s["A&B"] - t, s["A&C"] - t, s["B&C"] - t
        a, b, cc = s["A"] - ab - ac - t, s["B"] - ab - bc - t, s["C"] - ac - bc - t
        return exact(a + b + cc + ab + ac + bc + t)

    return k, c


@key("ch1-codes")
def _():
    def k(p):
        return str(p["n"] ** p["L"])

    def c(p, n_, rng):
        return exact(sum(1 for _ in product(range(p["n"]), repeat=p["L"])))

    return k, c


@key("ch1-podium")
def _():
    def k(p):
        return str(factorial(p["n"]) // factorial(p["n"] - p["p"]))

    def c(p, n_, rng):
        return exact(sum(1 for _ in permutations(range(p["n"]), p["p"])))

    return k, c


@key("ch1-committee")
def _():
    def k(p):
        return str(factorial(p["n"]) // (factorial(p["p"]) * factorial(p["n"] - p["p"])))

    def c(p, n_, rng):
        return exact(sum(1 for _ in combinations(range(p["n"]), p["p"])))

    return k, c


@key("ch1-committee-atleast")
def _():
    def k(p):
        return str(comb(p["m"] + p["w"], p["k"]) - comb(p["m"], p["k"]))

    def c(p, n_, rng):  # people 0..m-1 are men
        return exact(
            sum(1 for s in combinations(range(p["m"] + p["w"]), p["k"]) if max(s) >= p["m"])
        )

    return k, c


@key("ch1-seating-apart")
def _():
    def k(p):
        n = p["n"]
        return str(factorial(n) - 2 * factorial(n - 1))

    def c(p, n_, rng):
        return exact(
            sum(1 for s in permutations(range(p["n"])) if abs(s.index(0) - s.index(1)) != 1)
        )

    return k, c


@key("ch1-anagrams")
def _():
    def k(p):
        w = p["word"]
        out = factorial(len(w))
        for ch in set(w):
            out //= factorial(w.count(ch))
        return str(out)

    def c(p, n_, rng):
        return exact(len(set(permutations(p["word"]))))

    return k, c


@key("ch1-grid-paths")
def _():
    def k(p):
        return str(comb(p["a"] + p["b"], p["a"]))

    def c(p, n_, rng):
        return exact(
            sum(1 for m in product("RU", repeat=p["a"] + p["b"]) if m.count("R") == p["a"])
        )

    return k, c


@key("ch1-plates")
def _():
    # L distinct letters from an alphabet of n, then D digits with repetition
    def k(p):
        return str(perm(p["n"], p["L"]) * 10 ** p["D"])

    def c(p, n_, rng):
        letters = sum(1 for _ in permutations(range(p["n"]), p["L"]))
        digits = sum(1 for _ in product(range(10), repeat=p["D"]))
        return exact(letters * digits)

    return k, c
