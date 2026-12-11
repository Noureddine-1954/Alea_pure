from fractions import Fraction as F

from alea.bench.families import fam


def _probs(r, k, den=None):
    den = den or r.choice([6, 8, 10, 12])
    cuts = sorted(r.sample(range(1, den), k - 1))
    w = [b - a for a, b in zip([0, *cuts], [*cuts, den], strict=True)]
    return [str(F(x, den)) for x in w]


def _law(r, k=None):
    k = k or r.randint(3, 5)
    vals = sorted(r.sample(range(-3, 8), k))
    return {"values": vals, "probs": _probs(r, k)}


def _tab(p):
    return (
        "\n\n| $x$ | "
        + " | ".join(str(v) for v in p["values"])
        + " |\n|---" * (len(p["values"]) + 1)
        + "|\n| $P(X=x)$ | "
        + " | ".join(p["probs"])
        + " |\n\n"
    )


fam(
    id="ch4-law-max-dice",
    chapter=4,
    answer_type="distribution",
    gen=lambda r: {"faces": r.choice([4, 6, 8]), "f": r.choice(["max", "min"])},
    fr=lambda p: (
        f"On lance deux dés équilibrés à {p['faces']} faces (numérotées de 1 à {p['faces']}) et on note $X$ le "
        + ("plus grand" if p["f"] == "max" else "plus petit")
        + " des deux résultats. Déterminer la loi de $X$."
    ),
    model=lambda p: f"X = {p['f']}(D1, D2) on {{1..{p['faces']}}}²",
    assumptions=["dés équilibrés et indépendants"],
    gold_chunks=["ch3-s18", "ch4-s3"],
    tools=["make_space", "rv_from_space"],
)
fam(
    id="ch4-cdf",
    chapter=4,
    gen=lambda r: (
        lambda law: {**law, "x": str(r.choice(law["values"][:-1]) + r.choice([0, F(1, 2)]))}
    )(_law(r)),
    fr=lambda p: (
        "Une variable aléatoire $X$ a pour loi :"
        + _tab(p)
        + f"Calculer $F({p['x']})$, où $F$ est la fonction de répartition de $X$."
    ),
    model=lambda p: "F(x) = sum of P(X = v) for v <= x",
    gold_chunks=["ch4-s9", "ch4-s10"],
    tools=["make_rv", "cdf"],
)


def _game(r):
    S = sorted(r.sample(range(1, 7), r.randint(1, 3)))
    return {"S": S, "win": r.randint(1, 5), "bet": r.randint(1, 3)}


def _game_fr(p, what):
    faces = (
        ", ".join(str(s) for s in p["S"][:-1])
        + (" ou " if len(p["S"]) > 1 else "")
        + str(p["S"][-1])
    )
    return (
        f"On lance un dé équilibré. Un joueur mise {p['bet']} dirham(s) : s'il obtient {faces}, il récupère sa mise et gagne {p['win']} dirham(s) ; "
        f"sinon il perd sa mise. Soit $G$ le gain algébrique du joueur. Calculer {what}."
    )


fam(
    id="ch4-game-expectation",
    chapter=4,
    gen=_game,
    fr=lambda p: _game_fr(p, "$E(G)$"),
    model=lambda p: f"G ∈ {{{p['win']}, -{p['bet']}}}, P(G = {p['win']}) = {len(p['S'])}/6",
    assumptions=["dé équilibré"],
    gold_chunks=["ch3-s9", "ch4-s16"],
    tools=["make_rv", "expectation"],
)
fam(
    id="ch4-game-variance",
    chapter=4,
    gen=_game,
    fr=lambda p: _game_fr(p, "la variance $V(G)$"),
    difficulty=2,
    model=lambda p: "V(G) = E(G²) - E(G)²",
    assumptions=["dé équilibré"],
    gold_chunks=["ch3-s9", "ch4-s20", "ch4-s22"],
    tools=["make_rv", "variance"],
)
fam(
    id="ch4-function-expectation",
    chapter=4,
    gen=lambda r: {**_law(r), "a": r.randint(0, 3)},
    fr=lambda p: (
        "Soit $X$ une variable aléatoire de loi :"
        + _tab(p)
        + f"On pose $Y = (X - {p['a']})^2$. Calculer $E(Y)$."
    ),
    model=lambda p: f"E(g(X)) = sum (x - {p['a']})² P(X = x)",
    gold_chunks=["ch4-s14", "ch4-s16"],
    tools=["make_rv", "rv_from_function", "expectation"],
)
fam(
    id="ch4-table-variance",
    chapter=4,
    gen=lambda r: _law(r),
    fr=lambda p: (
        "Une variable aléatoire $X$ a pour loi :" + _tab(p) + "Calculer la variance de $X$."
    ),
    model=lambda p: "V(X) = E(X²) - E(X)²",
    gold_chunks=["ch4-s20", "ch4-s21"],
    tools=["make_rv", "variance"],
)


def _joint(r):
    xs, ys = sorted(r.sample(range(0, 4), 2)), sorted(r.sample(range(-1, 4), 3))
    flat = _probs(r, 6, r.choice([12, 20, 24]))
    return {
        "xs": xs,
        "ys": ys,
        "table": [flat[:3], flat[3:]],
        "i": r.randint(0, 1),
        "j": r.randint(0, 2),
    }


def _jtab(p):
    head = (
        "| $X \\backslash Y$ | " + " | ".join(str(y) for y in p["ys"]) + " |\n|---|---|---|---|\n"
    )
    return (
        "\n\n"
        + head
        + "\n".join(
            f"| {x} | " + " | ".join(row) + " |" for x, row in zip(p["xs"], p["table"], strict=True)
        )
        + "\n\n"
    )


fam(
    id="ch4-joint-conditional",
    chapter=4,
    gen=_joint,
    difficulty=2,
    fr=lambda p: (
        "La loi du couple $(X, Y)$ est donnée par le tableau :"
        + _jtab(p)
        + f"Calculer $P(X = {p['xs'][p['i']]} \\mid Y = {p['ys'][p['j']]})$."
    ),
    model=lambda p: "P(X = x | Y = y) = P(X = x, Y = y) / P(Y = y)",
    gold_chunks=["ch4-s32", "ch4-s33"],
    tools=["make_joint", "conditional_law"],
)
fam(
    id="ch4-joint-marginal",
    chapter=4,
    gen=_joint,
    fr=lambda p: (
        "La loi du couple $(X, Y)$ est donnée par le tableau :" + _jtab(p) + "Calculer $E(Y)$."
    ),
    model=lambda p: "marginal law of Y then E(Y)",
    gold_chunks=["ch4-s29", "ch4-s30"],
    tools=["make_joint", "marginal", "expectation"],
)
fam(
    id="ch4-covariance",
    chapter=4,
    gen=_joint,
    difficulty=2,
    fr=lambda p: (
        "La loi du couple $(X, Y)$ est donnée par le tableau :"
        + _jtab(p)
        + "Calculer la covariance $\\mathrm{Cov}(X, Y)$."
    ),
    model=lambda p: "Cov(X, Y) = E(XY) - E(X)E(Y)",
    gold_chunks=["ch4-s41", "ch4-s42"],
    tools=["make_joint", "covariance"],
)


def _sum(r):
    x, y = _law(r, 3), _law(r, 3)
    sums = sorted({a + b for a in x["values"] for b in y["values"]})
    return {"x": x, "y": y, "s": r.choice(sums)}


fam(
    id="ch4-sum-law",
    chapter=4,
    gen=_sum,
    difficulty=2,
    fr=lambda p: (
        "Soient $X$ et $Y$ deux variables aléatoires indépendantes. La loi de $X$ est :"
        + _tab(p["x"])
        + "et celle de $Y$ est :"
        + _tab(p["y"]).replace("X=x", "Y=y").replace("$x$", "$y$")
        + f"Calculer $P(X + Y = {p['s']})$."
    ),
    model=lambda p: "convolution: sum over x of P(X = x) P(Y = s - x)",
    assumptions=["X et Y indépendantes"],
    gold_chunks=["ch4-s37", "ch4-s38"],
    tools=["make_rv", "sum_independent", "pmf"],
)
