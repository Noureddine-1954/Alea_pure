from alea.bench.families import fam

TABLE = {"abs": 2e-4}  # answers read from the normal table (4 decimals)


def _power(r):
    return {"k": r.randint(1, 3), "a": r.choice([1, 2, 3])}


def _dens(p, c="c"):
    return f"$f(x) = {c}\\,x^{{{p['k']}}}$ si $0 \\le x \\le {p['a']}$ et $f(x) = 0$ sinon"


fam(
    id="ch6-density-constant",
    chapter=6,
    answer_type="expression",
    gen=_power,
    fr=lambda p: (
        f"Soit $X$ une variable aléatoire de densité {_dens(p)}. Déterminer la constante $c$."
    ),
    model=lambda p: "∫ f = 1",
    gold_chunks=["ch6-s6", "ch6-s7"],
    tools=["find_constant"],
)
fam(
    id="ch6-density-prob",
    chapter=6,
    answer_type="expression",
    gen=lambda r: (lambda p: {**p, "b": f"{p['a']}/{r.choice([2, 3, 4])}"})(_power(r)),
    fr=lambda p: (
        f"Soit $X$ une variable aléatoire de densité {_dens(p, 'c')}, où $c$ est la constante qui fait de $f$ une densité. Calculer $P(X \\le {p['b']})$."
    ),
    model=lambda p: "find c, then ∫_0^b f",
    gold_chunks=["ch6-s8", "ch6-s9"],
    tools=["find_constant", "make_density", "prob_interval"],
    difficulty=2,
)
fam(
    id="ch6-density-expectation",
    chapter=6,
    answer_type="expression",
    gen=_power,
    fr=lambda p: (
        f"Soit $X$ une variable aléatoire de densité {_dens(p, 'c')}, où $c$ est la constante qui fait de $f$ une densité. Calculer $E(X)$."
    ),
    model=lambda p: "E(X) = ∫ x f(x) dx",
    gold_chunks=["ch6-s15"],
    tools=["find_constant", "make_density", "expectation_continuous"],
    difficulty=2,
)
fam(
    id="ch6-density-median",
    chapter=6,
    answer_type="expression",
    tolerance={"rel": 1e-6},
    gen=_power,
    difficulty=2,
    fr=lambda p: (
        f"Soit $X$ une variable aléatoire de densité {_dens(p, 'c')}, où $c$ est la constante qui fait de $f$ une densité. Déterminer la médiane de $X$."
    ),
    model=lambda p: "F(m) = 1/2",
    gold_chunks=["ch6-s11", "ch6-s21"],
    tools=["find_constant", "make_density", "quantile"],
)
fam(
    id="ch6-exp-memoryless",
    chapter=6,
    answer_type="expression",
    gen=lambda r: {
        "lam": r.choice(["1/2", "1/5", "1/10", "2"]),
        "s": r.choice(["1", "2", "5"]),
        "t": r.choice(["1", "2", "3"]),
    },
    fr=lambda p: (
        f"La durée de vie $X$ (en années) d'un composant suit une loi exponentielle de paramètre $\\lambda = {p['lam']}$. "
        f"Sachant que le composant fonctionne encore après {p['s']} an(s), quelle est la probabilité qu'il fonctionne encore {p['t']} an(s) de plus ?"
    ),
    model=lambda p: "memoryless: P(X > s + t | X > s) = P(X > t) = exp(-λt)",
    gold_chunks=["ch6-s36", "ch6-s37"],
    tools=["exponential_memoryless"],
)
fam(
    id="ch6-exp-interval",
    chapter=6,
    answer_type="expression",
    gen=lambda r: (
        lambda a: {
            "lam": r.choice(["1/2", "1/3", "1/4", "1"]),
            "a": str(a),
            "b": str(a + r.randint(1, 3)),
        }
    )(r.randint(0, 3)),
    fr=lambda p: (
        f"Le temps d'attente $X$ (en minutes) à un guichet suit une loi exponentielle de paramètre $\\lambda = {p['lam']}$. "
        f"Calculer $P({p['a']} \\le X \\le {p['b']})$."
    ),
    model=lambda p: "exp(-λa) - exp(-λb)",
    gold_chunks=["ch6-s36"],
    tools=["law_prob_continuous"],
)


def _normal(r):
    mu, sigma = r.choice([10, 50, 100, 12]), r.choice([2, 4, 5, 10])
    z = r.choice([-1, 1]) * r.randint(5, 50) * 0.05
    return {"mu": mu, "sigma": sigma, "x": round(mu + z * sigma, 2)}


fam(
    id="ch6-normal-table",
    chapter=6,
    answer_type="real",
    tolerance=TABLE,
    gen=_normal,
    fr=lambda p: (
        f"La note $X$ obtenue à un examen suit une loi normale $\\mathcal{{N}}({p['mu']}, {p['sigma']}^2)$. "
        f"Calculer $P(X \\le {p['x']})$ à l'aide de la table de la loi normale centrée réduite."
    ),
    model=lambda p: "standardize: Φ((x - μ)/σ)",
    assumptions=["σ est l'écart-type"],
    gold_chunks=["ch6-s44", "ch6-s45", "ch6-s49"],
    tools=["standardize_normal"],
)


def _interval(r):
    p = _normal(r)
    zb = r.randint(1, 50) * 0.05
    za = -r.randint(1, 50) * 0.05
    return {**p, "a": round(p["mu"] + za * p["sigma"], 2), "b": round(p["mu"] + zb * p["sigma"], 2)}


fam(
    id="ch6-normal-interval",
    chapter=6,
    answer_type="real",
    tolerance=TABLE,
    gen=_interval,
    difficulty=2,
    fr=lambda p: (
        f"Le diamètre $X$ (en mm) d'une pièce suit une loi normale de moyenne {p['mu']} et d'écart-type {p['sigma']}. "
        f"Calculer $P({p['a']} \\le X \\le {p['b']})$ à l'aide de la table."
    ),
    model=lambda p: "Φ(z_b) - Φ(z_a)",
    gold_chunks=["ch6-s45", "ch6-s49", "ch6-s50"],
    tools=["standardize_normal", "law_prob_continuous"],
)


def _nsum(r):
    s1, s2 = r.choice([(3, 4), (6, 8), (12, 16)])  # sd of the sum 5, 10, 20: z exact to 2 decimals
    m1, m2 = r.randint(10, 40), r.randint(10, 40)
    s = (s1 * s1 + s2 * s2) ** 0.5
    return {
        "m1": m1,
        "m2": m2,
        "s1": s1,
        "s2": s2,
        "c": round(m1 + m2 + r.choice([-1, 1]) * r.randint(1, 40) * 0.05 * s, 2),
    }


fam(
    id="ch6-normal-sum",
    chapter=6,
    answer_type="real",
    tolerance=TABLE,
    gen=_nsum,
    difficulty=3,
    fr=lambda p: (
        f"Deux tâches successives ont des durées indépendantes $X \\sim \\mathcal{{N}}({p['m1']}, {p['s1']}^2)$ et $Y \\sim \\mathcal{{N}}({p['m2']}, {p['s2']}^2)$ (en minutes). "
        f"Calculer la probabilité que la durée totale ne dépasse pas {p['c']} minutes."
    ),
    model=lambda p: "X + Y ~ N(m1 + m2, s1² + s2²)",
    assumptions=["X et Y indépendantes"],
    gold_chunks=["ch6-s46", "ch6-s47"],
    tools=["standardize_normal", "law_prob_continuous"],
)
# (n, p) with sd = sqrt(np(1-p)) in {5, 10, 25}: z = (k + 0.5 - np)/sd is exact to 2 decimals
fam(
    id="ch6-normal-approx-binom",
    chapter=6,
    answer_type="real",
    tolerance=TABLE,
    difficulty=3,
    gen=lambda r: (
        lambda n, p: {
            "n": n,
            "p": p,
            "k": n * int(p.split("/")[0]) // int(p.split("/")[1]) + r.randint(-8, 8),
        }
    )(*r.choice([(100, "1/2"), (400, "1/2"), (2500, "1/2"), (625, "1/5")])),
    fr=lambda p: (
        f"On lance {p['n']} fois une expérience dont la probabilité de succès est {p['p']}. Soit $X$ le nombre de succès. "
        f"En utilisant l'approximation par la loi normale avec correction de continuité, calculer $P(X \\le {p['k']})$."
    ),
    model=lambda p: "B(n, p) ≈ N(np, np(1-p)); P(X <= k) ≈ Φ((k + 0.5 - np)/√(np(1-p)))",
    gold_chunks=["ch6-s68", "ch6-s69"],
    tools=["normal_approx"],
)
fam(
    id="ch6-chebyshev",
    chapter=6,
    gen=lambda r: {
        "var": r.choice(["4", "9", "1/4", "25"]),
        "eps": r.choice(["3", "5", "6", "10"]),
    },
    fr=lambda p: (
        f"Une variable aléatoire $X$ a une variance égale à {p['var']}. À l'aide de l'inégalité de Bienaymé-Tchebychev, "
        f"donner un majorant de $P(|X - E(X)| \\ge {p['eps']})$."
    ),
    model=lambda p: "P(|X - E(X)| >= ε) <= V(X)/ε²",
    gold_chunks=["ch6-s59", "ch6-s60"],
    tools=["chebyshev_bound"],
)
fam(
    id="ch6-uniform",
    chapter=6,
    gen=lambda r: (
        lambda a, b: (lambda c: {"a": a, "b": b, "c": c, "d": r.randint(c + 1, b)})(
            r.randint(a, b - 1)
        )
    )(*r.choice([(0, 10), (0, 30), (5, 20), (0, 60)])),
    fr=lambda p: (
        f"Un bus passe toutes les {p['b'] - p['a']} minutes ; l'instant d'arrivée $X$ d'un voyageur suit une loi uniforme sur $[{p['a']}, {p['b']}]$. "
        f"Calculer $P({p['c']} \\le X \\le {p['d']})$."
    ),
    model=lambda p: "(d - c)/(b - a)",
    gold_chunks=["ch6-s31", "ch6-s32"],
    tools=["law_prob_continuous"],
)
fam(
    id="ch6-var-combination",
    chapter=6,
    difficulty=2,
    gen=lambda r: {
        "vx": r.randint(1, 9),
        "vy": r.randint(1, 9),
        "cov": r.choice([-1, 0, 1, 2]),
        "a": r.choice([1, 2, 3]),
        "b": r.choice([-1, 1, 2]),
    },
    fr=lambda p: (
        f"Soit $(X, Y)$ un couple de variables aléatoires de matrice de variance-covariance "
        f"$\\begin{{pmatrix}} {p['vx']} & {p['cov']} \\\\ {p['cov']} & {p['vy']} \\end{{pmatrix}}$. Calculer $V({p['a']}X {'+' if p['b'] > 0 else '-'} {abs(p['b'])}Y)$."
    ),
    model=lambda p: "V(aX + bY) = a²V(X) + b²V(Y) + 2ab Cov(X, Y)",
    gold_chunks=["ch6-s25", "ch6-s26", "ch6-s27"],
    tools=["covariance"],
)
