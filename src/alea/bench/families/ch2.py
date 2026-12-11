from fractions import Fraction as F

from alea.bench.families import fam

OPFR = {"=": "égale à", ">=": "supérieure ou égale à", "<=": "inférieure ou égale à"}

fam(
    id="ch2-dice-sum",
    chapter=2,
    gen=lambda r: {"op": r.choice(["=", ">=", "<="]), "s": r.randint(3, 11)},
    fr=lambda p: (
        f"On lance deux dés équilibrés à six faces. Quelle est la probabilité que la somme des deux faces soit {OPFR[p['op']]} {p['s']} ?"
    ),
    model=lambda p: "Ω = {1..6}², 36 equiprobable outcomes",
    assumptions=["dés équilibrés", "lancers indépendants"],
    gold_chunks=["ch2-s22", "ch2-s23"],
    tools=["make_space", "make_event", "prob_event"],
)
fam(
    id="ch2-coins-exactly",
    chapter=2,
    gen=lambda r: (lambda n: {"n": n, "k": r.randint(1, n - 1)})(r.randint(3, 8)),
    fr=lambda p: (
        f"On lance {p['n']} fois une pièce de monnaie équilibrée, de façon indépendante. Quelle est la probabilité d'obtenir exactement {p['k']} fois pile ?"
    ),
    model=lambda p: f"C_{p['n']}^{p['k']} / 2^{p['n']}",
    assumptions=["pièce équilibrée", "lancers indépendants"],
    gold_chunks=["ch2-s22", "ch5-s11"],
    tools=["make_space", "make_event", "prob_event", "law_prob"],
)
fam(
    id="ch2-cards-ace",
    chapter=2,
    difficulty=2,
    gen=lambda r: {"h": r.randint(2, 6)},
    fr=lambda p: (
        f"On tire simultanément {p['h']} cartes d'un jeu de 32 cartes. Quelle est la probabilité d'obtenir au moins un as ?"
    ),
    model=lambda p: f"1 - C_28^{p['h']} / C_32^{p['h']}",
    assumptions=["tirage simultané (sans remise)", "toutes les mains équiprobables"],
    gold_chunks=["ch2-s22", "ch1-s52"],
    tools=["combinations", "make_space", "prob_event"],
)
fam(
    id="ch2-urn-same-color",
    chapter=2,
    gen=lambda r: {"r": r.randint(2, 8), "b": r.randint(2, 8)},
    fr=lambda p: (
        f"Une urne contient {p['r']} boules rouges et {p['b']} boules bleues. On tire simultanément deux boules. Quelle est la probabilité qu'elles soient de la même couleur ?"
    ),
    model=lambda p: "(C_r^2 + C_b^2) / C_{r+b}^2",
    assumptions=["tirage sans remise", "boules indiscernables au toucher"],
    gold_chunks=["ch2-s22", "ch1-s52"],
    tools=["make_space", "make_event", "prob_event"],
)
fam(
    id="ch2-urn-with-replacement",
    chapter=2,
    gen=lambda r: {"r": r.randint(1, 6), "b": r.randint(2, 7)},
    fr=lambda p: (
        f"Une urne contient {p['r']} boules rouges et {p['b']} boules noires. On tire successivement trois boules en remettant chaque fois la boule tirée dans l'urne. Quelle est la probabilité d'obtenir au moins deux boules rouges ?"
    ),
    model=lambda p: "B(3, r/(r+b)), P(X >= 2)",
    assumptions=["tirages avec remise, indépendants"],
    gold_chunks=["ch2-s24", "ch5-s11"],
    tools=["law_prob"],
)
fam(
    id="ch2-exactly-two",
    chapter=2,
    difficulty=2,
    gen=lambda r: {
        "probs": [r.choice(["1/2", "1/3", "2/3", "1/4", "3/4", "2/5", "3/5"]) for _ in range(3)]
    },
    fr=lambda p: (
        f"Trois tireurs visent une cible indépendamment. Leurs probabilités respectives d'atteindre la cible sont {p['probs'][0]}, {p['probs'][1]} et {p['probs'][2]}. "
        "Quelle est la probabilité que la cible soit atteinte exactement deux fois ?"
    ),
    model=lambda p: "P((A∩B∩C̄) ∪ (A∩B̄∩C) ∪ (Ā∩B∩C)), disjoint union of independent intersections",
    assumptions=["tirs indépendants"],
    gold_chunks=["ch2-s24", "ch2-s27"],
    tools=["make_space", "make_event", "prob_event"],
)


def _indep(r):
    pa, pb = r.choice(["1/2", "1/3", "2/5", "1/4"]), r.choice(["1/2", "1/3", "3/5", "3/4"])
    pab = F(pa) * F(pb) if r.random() < 0.5 else F(pa) * F(pb) + F(1, 20)
    return {"pa": pa, "pb": pb, "pab": str(pab)}


fam(
    id="ch2-independence",
    chapter=2,
    answer_type="text",
    gen=_indep,
    fr=lambda p: (
        f"Soient $A$ et $B$ deux événements tels que $P(A) = {p['pa']}$, $P(B) = {p['pb']}$ et $P(A \\cap B) = {p['pab']}$. "
        "Les événements $A$ et $B$ sont-ils indépendants ? (Réponse attendue : true ou false.)"
    ),
    model=lambda p: "compare P(A∩B) with P(A)P(B)",
    gold_chunks=["ch2-s24", "ch2-s25"],
    tools=["check_independence"],
)


def _table(r):
    t = [[r.randint(5, 30) for _ in range(3)] for _ in range(2)]
    return {"table": t, "i": r.randint(0, 1), "j": r.randint(0, 2)}


SEX = ["fille", "garçon"]
OPT = ["Informatique", "Génie civil", "Électrique"]
fam(
    id="ch2-cond-table",
    chapter=2,
    gen=_table,
    fr=lambda p: (
        "Les élèves d'une école se répartissent ainsi :\n\n| | "
        + " | ".join(OPT)
        + " |\n|---|---|---|---|\n"
        + "\n".join(
            f"| {SEX[i].capitalize()}s | " + " | ".join(str(c) for c in row) + " |"
            for i, row in enumerate(p["table"])
        )
        + f"\n\nOn choisit un élève au hasard. Sachant qu'il est en {OPT[p['j']]}, quelle est la probabilité que ce soit un{'e' if p['i'] == 0 else ''} {SEX[p['i']]} ?"
    ),
    model=lambda p: "P(sex | option) = n(sex ∩ option) / n(option)",
    assumptions=["élève choisi uniformément"],
    gold_chunks=["ch2-s29", "ch2-s31"],
    tools=["conditional_prob"],
)


def _factories(r):
    k = r.choice([2, 3])
    shares = {
        2: [["1/2", "1/2"], ["3/5", "2/5"], ["7/10", "3/10"]],
        3: [["1/2", "3/10", "1/5"], ["2/5", "7/20", "1/4"]],
    }[k]
    return {
        "shares": r.choice(shares),
        "defects": [r.choice(["1/100", "1/50", "3/100", "1/20", "1/25"]) for _ in range(k)],
    }


fam(
    id="ch2-total-prob",
    chapter=2,
    gen=_factories,
    fr=lambda p: (
        f"Une entreprise fabrique des pièces sur {len(p['shares'])} machines. "
        + ", ".join(
            f"la machine M{i + 1} produit une proportion {s} des pièces avec un taux de défaut {d}"
            for i, (s, d) in enumerate(zip(p["shares"], p["defects"], strict=True))
        )
        + ". On prélève une pièce au hasard dans la production. Quelle est la probabilité qu'elle soit défectueuse ?"
    ),
    model=lambda p: "total probability over the machines",
    gold_chunks=["ch2-s36", "ch2-s37"],
    tools=["total_probability"],
)
fam(
    id="ch2-bayes-test",
    chapter=2,
    difficulty=2,
    gen=lambda r: {
        "prev": r.choice(["1/100", "1/50", "1/20", "1/10"]),
        "sens": r.choice(["9/10", "19/20", "99/100"]),
        "spec": r.choice(["9/10", "19/20", "49/50"]),
    },
    fr=lambda p: (
        f"Une maladie touche une proportion {p['prev']} de la population. Un test de dépistage est positif chez un malade avec probabilité {p['sens']} "
        f"et négatif chez une personne saine avec probabilité {p['spec']}. Une personne a un test positif. Quelle est la probabilité qu'elle soit malade ?"
    ),
    model=lambda p: "Bayes: P(M | +) = P(+|M)P(M) / P(+)",
    gold_chunks=["ch2-s36", "ch2-s38"],
    tools=["bayes"],
)
fam(
    id="ch2-tree-draws",
    chapter=2,
    difficulty=2,
    gen=lambda r: {"r": r.randint(2, 7), "b": r.randint(2, 7)},
    fr=lambda p: (
        f"Une urne contient {p['r']} boules rouges et {p['b']} boules vertes. On tire successivement deux boules sans remise. "
        "Sachant que la deuxième boule tirée est rouge, quelle est la probabilité que la première soit rouge ?"
    ),
    model=lambda p: "tree + Bayes: P(R1 | R2) = P(R1 ∩ R2) / P(R2)",
    assumptions=["tirages sans remise"],
    gold_chunks=["ch2-s29", "ch2-s36"],
    tools=["plot_tree", "bayes"],
)
