from alea.bench.families import fam

NAMES = ["Amine", "Salma", "Youssef", "Imane", "Omar", "Hajar", "Karim", "Nadia"]

fam(
    id="ch1-set-ops",
    chapter=1,
    answer_type="integer",
    gen=lambda r: {
        "n": r.choice([30, 40, 50, 60, 100]),
        "a": r.choice([2, 3, 4]),
        "b": r.choice([5, 6, 7]),
        "q": r.choice(["A-B", "none"]),
    },
    fr=lambda p: (
        f"Soit $U = \\{{1, 2, \\dots, {p['n']}\\}}$, $A$ l'ensemble des multiples de {p['a']} et $B$ celui des multiples de {p['b']} dans $U$. "
        + (
            "Déterminer le cardinal de $A \\setminus B$."
            if p["q"] == "A-B"
            else "Combien d'éléments de $U$ ne sont ni dans $A$ ni dans $B$ ?"
        )
    ),
    model=lambda p: (
        "card(A \\ B) = card(A) - card(A ∩ B)"
        if p["q"] == "A-B"
        else "card(complement of A ∪ B) = n - card(A ∪ B)"
    ),
    gold_chunks=["ch1-s10", "ch1-s11", "ch1-s15"],
    tools=["inclusion_exclusion"],
)
fam(
    id="ch1-incl-excl-2",
    chapter=1,
    answer_type="integer",
    gen=lambda r: (
        lambda N, a, b: {
            "N": N,
            "a": a,
            "b": b,
            "ab": r.randint(max(1, a + b - N + 1), min(a, b) - 1),
        }
    )(r.choice([40, 50, 60, 80]), r.randint(12, 30), r.randint(10, 25)),
    fr=lambda p: (
        f"Dans une promotion de {p['N']} étudiants, {p['a']} pratiquent le football, {p['b']} le basket et {p['ab']} les deux sports. "
        "Combien d'étudiants ne pratiquent aucun de ces deux sports ?"
    ),
    model=lambda p: "N - card(F ∪ B) with card(F ∪ B) = card(F) + card(B) - card(F ∩ B)",
    gold_chunks=["ch1-s15", "ch1-s21", "ch1-s22"],
    tools=["inclusion_exclusion"],
)


def _sizes3(r):
    t = r.randint(1, 4)
    ab, ac, bc = (t + r.randint(0, 5) for _ in range(3))
    a, b, c = (x + r.randint(2, 12) for x in (ab + ac - t, ab + bc - t, ac + bc - t))
    return {"sizes": {"A": a, "B": b, "C": c, "A&B": ab, "A&C": ac, "B&C": bc, "A&B&C": t}}


fam(
    id="ch1-incl-excl-3",
    chapter=1,
    answer_type="integer",
    difficulty=2,
    gen=_sizes3,
    fr=lambda p: (
        lambda s: (
            f"Une enquête porte sur trois journaux A, B et C. {s['A']} personnes lisent A, {s['B']} lisent B, {s['C']} lisent C, "
            f"{s['A&B']} lisent A et B, {s['A&C']} lisent A et C, {s['B&C']} lisent B et C, et {s['A&B&C']} lisent les trois. "
            "Combien de personnes lisent au moins un journal ?"
        )
    )(p["sizes"]),
    model=lambda p: "card(A ∪ B ∪ C) by inclusion-exclusion for three sets",
    gold_chunks=["ch1-s16"],
    tools=["inclusion_exclusion"],
)
fam(
    id="ch1-codes",
    chapter=1,
    answer_type="integer",
    gen=lambda r: {"n": r.choice([4, 5, 6, 8, 10]), "L": r.choice([3, 4, 5])},
    fr=lambda p: (
        f"Un cadenas possède {p['L']} molettes portant chacune les chiffres de 1 à {p['n']}. Combien de codes différents peut-on former ?"
    ),
    model=lambda p: f"arrangements with repetition: {p['n']}^{p['L']}",
    gold_chunks=["ch1-s30", "ch1-s31"],
    tools=["arrangements"],
    assumptions=["chiffres répétables"],
)
fam(
    id="ch1-podium",
    chapter=1,
    answer_type="integer",
    gen=lambda r: {"n": r.randint(6, 10), "p": 3},
    fr=lambda p: (
        f"{p['n']} coureurs participent à une course. Combien de podiums (premier, deuxième, troisième) différents sont possibles ?"
    ),
    model=lambda p: f"A_{p['n']}^3 (ordered, no repetition)",
    gold_chunks=["ch1-s36", "ch1-s37"],
    tools=["arrangements"],
)
fam(
    id="ch1-committee",
    chapter=1,
    answer_type="integer",
    gen=lambda r: {"n": r.randint(8, 16), "p": r.randint(3, 5)},
    fr=lambda p: (
        f"Un club de {p['n']} membres doit désigner un comité de {p['p']} personnes (sans fonctions distinctes). Combien de comités différents peut-on former ?"
    ),
    model=lambda p: f"C_{p['n']}^{p['p']}",
    gold_chunks=["ch1-s52", "ch1-s53"],
    tools=["combinations"],
)
fam(
    id="ch1-committee-atleast",
    chapter=1,
    answer_type="integer",
    difficulty=2,
    gen=lambda r: {"m": r.randint(5, 8), "w": r.randint(3, 6), "k": r.randint(3, 4)},
    fr=lambda p: (
        f"Une classe compte {p['m']} garçons et {p['w']} filles. On choisit une délégation de {p['k']} élèves. "
        "Combien de délégations comportent au moins une fille ?"
    ),
    model=lambda p: f"C_{p['m'] + p['w']}^{p['k']} - C_{p['m']}^{p['k']}",
    gold_chunks=["ch1-s52", "ch1-s59"],
    tools=["combinations"],
)
fam(
    id="ch1-seating-apart",
    chapter=1,
    answer_type="integer",
    difficulty=2,
    gen=lambda r: {"n": r.randint(5, 8), "who": r.sample(NAMES, 2)},
    fr=lambda p: (
        f"{p['n']} personnes, dont {p['who'][0]} et {p['who'][1]}, s'assoient sur un banc de {p['n']} places alignées. "
        f"De combien de façons peuvent-elles s'asseoir si {p['who'][0]} et {p['who'][1]} refusent d'être côte à côte ?"
    ),
    model=lambda p: f"{p['n']}! - 2 × {p['n'] - 1}!",
    gold_chunks=["ch1-s41", "ch1-s42"],
    tools=["permutations", "factorial"],
)
fam(
    id="ch1-anagrams",
    chapter=1,
    answer_type="integer",
    gen=lambda r: {
        "word": r.choice(
            [
                "BANANE",
                "ANANAS",
                "ABRICOT",
                "MAMMOUTH",
                "PAPILLON",
                "RADAR",
                "CERISE",
                "TOMATE",
                "BARBARA",
            ]
        )
    },
    fr=lambda p: (
        f"Combien d'anagrammes (ayant un sens ou non) peut-on former avec toutes les lettres du mot {p['word']} ?"
    ),
    model=lambda p: "permutations with repetition n!/(n1! n2! ...)",
    gold_chunks=["ch1-s47", "ch1-s48"],
    tools=["permutations"],
)
fam(
    id="ch1-grid-paths",
    chapter=1,
    answer_type="integer",
    difficulty=2,
    gen=lambda r: {"a": r.randint(3, 7), "b": r.randint(3, 6)},
    fr=lambda p: (
        f"Sur un quadrillage, on va du point $(0,0)$ au point $({p['a']},{p['b']})$ en ne faisant que des pas d'une unité vers la droite ou vers le haut. Combien de chemins différents existe-t-il ?"
    ),
    model=lambda p: f"C_{p['a'] + p['b']}^{p['a']}",
    gold_chunks=["ch1-s52", "ch1-s57"],
    tools=["combinations"],
)
fam(
    id="ch1-plates",
    chapter=1,
    answer_type="integer",
    difficulty=2,
    gen=lambda r: {"n": r.choice([5, 6, 8]), "L": 2, "D": r.choice([2, 3])},
    fr=lambda p: (
        f"Un code d'accès est formé de {p['L']} lettres distinctes choisies parmi {p['n']} lettres, suivies de {p['D']} chiffres (de 0 à 9, répétitions autorisées). Combien de codes différents existe-t-il ?"
    ),
    model=lambda p: f"A_{p['n']}^{p['L']} × 10^{p['D']}",
    gold_chunks=["ch1-s25", "ch1-s30", "ch1-s36"],
    tools=["arrangements"],
)
