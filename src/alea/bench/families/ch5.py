from alea.bench.families import fam

fam(
    id="ch5-binom-atleast",
    chapter=5,
    difficulty=2,
    gen=lambda r: {"n": r.randint(5, 12), "m": r.choice([3, 4, 5]), "r": r.randint(2, 4)},
    fr=lambda p: (
        f"Un QCM comporte {p['n']} questions indépendantes ; chaque question propose {p['m']} réponses dont une seule est correcte. "
        f"Un étudiant répond au hasard à chaque question. Quelle est la probabilité qu'il ait au moins {p['r']} bonnes réponses ?"
    ),
    model=lambda p: f"X ~ B({p['n']}, 1/{p['m']}), P(X >= {p['r']})",
    assumptions=["réponses au hasard, questions indépendantes"],
    gold_chunks=["ch5-s11", "ch5-s12"],
    tools=["law_prob"],
)
fam(
    id="ch5-binom-exact",
    chapter=5,
    gen=lambda r: (
        lambda n: {"n": n, "p": r.choice(["1/10", "1/5", "1/20", "3/10"]), "k": r.randint(0, 3)}
    )(r.randint(5, 15)),
    fr=lambda p: (
        f"Une machine produit des pièces dont une proportion {p['p']} est défectueuse, indépendamment les unes des autres. "
        f"On prélève {p['n']} pièces. Quelle est la probabilité d'obtenir exactement {p['k']} pièce(s) défectueuse(s) ?"
    ),
    model=lambda p: f"X ~ B({p['n']}, {p['p']}), P(X = {p['k']})",
    assumptions=["pièces indépendantes"],
    gold_chunks=["ch5-s11", "ch5-s12"],
    tools=["law_prob"],
)
fam(
    id="ch5-atleast-one",
    chapter=5,
    gen=lambda r: {"n": r.randint(3, 10), "p": r.choice(["1/6", "1/10", "1/4", "1/20"])},
    fr=lambda p: (
        f"Un joueur tente {p['n']} fois sa chance à un jeu, chaque tentative étant gagnante avec probabilité {p['p']}, indépendamment des autres. "
        "Quelle est la probabilité qu'il gagne au moins une fois ?"
    ),
    model=lambda p: f"1 - (1 - {p['p']})^{p['n']}",
    assumptions=["tentatives indépendantes"],
    gold_chunks=["ch5-s11", "ch2-s24"],
    tools=["law_prob"],
)
fam(
    id="ch5-poisson",
    chapter=5,
    answer_type="expression",
    gen=lambda r: {
        "lam": r.choice([1, 2, 3, 4]),
        "k": r.randint(0, 3),
        "op": r.choice(["=", "<="]),
    },
    fr=lambda p: (
        f"Le nombre d'appels reçus par un standard en une minute suit une loi de Poisson de paramètre {p['lam']}. "
        + (
            f"Quelle est la probabilité de recevoir exactement {p['k']} appel(s) en une minute ?"
            if p["op"] == "="
            else f"Quelle est la probabilité de recevoir au plus {p['k']} appel(s) en une minute ?"
        )
    ),
    model=lambda p: f"X ~ P({p['lam']})",
    gold_chunks=["ch5-s19", "ch5-s20"],
    tools=["law_prob"],
)
fam(
    id="ch5-poisson-approx",
    chapter=5,
    answer_type="expression",
    tolerance={"rel": 1e-3},
    difficulty=2,
    gen=lambda r: {
        "n": r.choice([100, 200, 400, 500]),
        "p": r.choice(["1/100", "1/200", "1/50"]),
        "k": r.randint(0, 4),
    },
    fr=lambda p: (
        f"On prélève {p['n']} articles. Chaque article est défectueux avec une probabilité de {p['p']}, indépendamment des autres. "
        f"En utilisant l'approximation de la loi binomiale par une loi de Poisson, calculer la probabilité d'obtenir exactement {p['k']} article(s) défectueux."
    ),
    model=lambda p: "B(n, p) ≈ P(np)",
    gold_chunks=["ch5-s22", "ch5-s23"],
    tools=["poisson_approx_binomial"],
)
fam(
    id="ch5-geometric",
    chapter=5,
    gen=lambda r: {
        "p": r.choice(["1/6", "1/4", "1/3", "1/5"]),
        "k": r.randint(2, 6),
        "q": r.choice(["=", ">"]),
    },
    fr=lambda p: (
        f"On répète une épreuve dont la probabilité de succès est {p['p']}, de façon indépendante, jusqu'au premier succès. "
        + (
            f"Quelle est la probabilité que le premier succès ait lieu exactement à l'essai numéro {p['k']} ?"
            if p["q"] == "="
            else f"Quelle est la probabilité qu'il faille plus de {p['k']} essais ?"
        )
    ),
    model=lambda p: f"X ~ G({p['p']}) on {{1, 2, ...}}",
    assumptions=["essais indépendants"],
    gold_chunks=["ch5-s25", "ch5-s26"],
    tools=["law_prob"],
)


def _lot(r):
    N = r.choice([20, 25, 30, 40])
    M = r.randint(3, 8)
    n = r.randint(3, 5)
    return {"N": N, "M": M, "n": n, "k": r.randint(0, min(2, n))}


fam(
    id="ch5-hypergeometric",
    chapter=5,
    gen=_lot,
    fr=lambda p: (
        f"Un lot de {p['N']} ampoules contient {p['M']} ampoules défectueuses. On prélève simultanément {p['n']} ampoules. "
        f"Quelle est la probabilité que l'échantillon contienne exactement {p['k']} ampoule(s) défectueuse(s) ?"
    ),
    model=lambda p: f"X ~ H({p['N']}, {p['n']}, {p['M']})",
    assumptions=["tirage sans remise"],
    gold_chunks=["ch5-s32", "ch5-s33"],
    tools=["law_prob"],
)
fam(
    id="ch5-with-replacement",
    chapter=5,
    gen=_lot,
    difficulty=2,
    fr=lambda p: (
        f"Un lot de {p['N']} ampoules contient {p['M']} ampoules défectueuses. On prélève successivement {p['n']} ampoules en remettant chaque fois l'ampoule tirée. "
        f"Quelle est la probabilité d'obtenir exactement {p['k']} ampoule(s) défectueuse(s) ?"
    ),
    model=lambda p: f"X ~ B({p['n']}, {p['M']}/{p['N']})",
    assumptions=["tirages avec remise, indépendants"],
    gold_chunks=["ch5-s11", "ch5-s34"],
    tools=["law_prob"],
)
fam(
    id="ch5-binom-variance",
    chapter=5,
    gen=lambda r: {"n": r.choice([20, 50, 100, 300]), "p": r.choice(["1/4", "1/3", "2/5", "1/10"])},
    fr=lambda p: (
        f"On lance {p['n']} fois une expérience dont la probabilité de succès est {p['p']}, de manière indépendante. "
        "Soit $X$ le nombre de succès. Calculer la variance de $X$."
    ),
    model=lambda p: "V(X) = np(1 - p)",
    gold_chunks=["ch5-s15", "ch5-s35"],
    tools=["law_moments"],
)
fam(
    id="ch5-uniform-discrete",
    chapter=5,
    gen=lambda r: {"n": r.choice([6, 8, 10, 12, 20])},
    fr=lambda p: (
        f"On choisit au hasard un entier $X$ entre 1 et {p['n']} (tous équiprobables). Calculer $V(X)$."
    ),
    model=lambda p: f"X ~ U({{1..{p['n']}}}), V(X) = (n² - 1)/12",
    gold_chunks=["ch5-s3", "ch5-s4"],
    tools=["law_moments"],
)
fam(
    id="ch5-poisson-mean",
    chapter=5,
    difficulty=2,
    gen=lambda r: {"lam": r.choice(["1/2", "2", "3", "5/2", "4", "3/2", "6"])},
    fr=lambda p: (
        f"Soit $X$ une variable aléatoire suivant une loi de Poisson de paramètre {p['lam']}. Calculer $E(X^2)$."
    ),
    model=lambda p: "E(X²) = V(X) + E(X)² = λ + λ²",
    gold_chunks=["ch5-s20", "ch5-s35"],
    tools=["law_moments"],
)
