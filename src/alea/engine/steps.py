"""Engine result type and bilingual (FR/EN) step templates."""

from __future__ import annotations

import contextvars
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

import sympy as sp

LANG: contextvars.ContextVar[str] = contextvars.ContextVar("alea_lang", default="fr")


@contextmanager
def use_lang(lang: str):
    if lang not in ("fr", "en"):
        raise ValueError(f"lang must be 'fr' or 'en', got {lang!r}")
    tok = LANG.set(lang)
    try:
        yield
    finally:
        LANG.reset(tok)


class EngineError(ValueError):
    """Domain error with a message that says what is wrong and how to fix it."""


def to_sympy(x: Any) -> sp.Expr:
    """Exact conversion: '1/3', 0.25, 3 -> Rational; other strings -> sympy expression."""
    if isinstance(x, sp.Basic):
        return x
    if isinstance(x, bool):
        raise EngineError(f"expected a number, got {x!r}")
    if isinstance(x, int):
        return sp.Integer(x)
    if isinstance(x, float):
        return sp.Rational(str(x))  # 0.1 -> 1/10, not the binary float
    if isinstance(x, str):
        s = x.strip().replace(",", ".") if x.count(",") == 1 and "(" not in x else x.strip()
        try:
            return sp.Rational(s)
        except (TypeError, ValueError):
            from alea.engine.expr import parse

            try:
                v = parse(s, ())
            except EngineError as e:
                raise EngineError(f"cannot read {x!r} as a number") from e
            if v.free_symbols:
                raise EngineError(f"cannot read {x!r} as a number") from None
            return v
    raise EngineError(f"expected a number, got {type(x).__name__}")


def decimal(x: Any, digits: int = 6) -> str:
    if isinstance(x, sp.logic.boolalg.BooleanAtom | bool):
        return str(bool(x)).lower()
    try:
        v = sp.N(to_sympy(x), digits)
    except (EngineError, TypeError, AttributeError):
        return str(x)
    if v.is_real is False or not v.is_number:
        return str(v)
    f = float(v)
    return f"{f:.{digits}g}"


def exact(x: Any) -> str:
    if isinstance(x, sp.logic.boolalg.BooleanAtom | bool):
        return str(bool(x)).lower()
    if isinstance(x, sp.Float):
        return f"{float(x):.15g}"
    if isinstance(x, sp.Basic):
        return sp.sstr(x)
    return str(x)


@dataclass
class Result:
    value: Any
    steps: list[str] = field(default_factory=list)
    object_id: str | None = None
    warnings: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)
    obj: Any = None  # created object (space, event, rv...), stored by the tool layer

    @property
    def exact(self) -> str:
        return exact(self.value)

    @property
    def decimal(self) -> str:
        return decimal(self.value)

    def to_dict(self) -> dict[str, Any]:
        d = {"value": self.exact, "exact": self.exact, "decimal": self.decimal, "steps": self.steps}
        if self.object_id:
            d["object_id"] = self.object_id
        if self.warnings:
            d["warnings"] = self.warnings
        d.update({k: (exact(v) if isinstance(v, sp.Basic) else v) for k, v in self.extra.items()})
        return d


T: dict[str, dict[str, str]] = {
    # counting
    "factorial": {"fr": "{n}! = {v}", "en": "{n}! = {v}"},
    "arr_norep": {
        "fr": "Arrangements sans répétition : A({n},{p}) = {n}!/({n}-{p})! = {v}",
        "en": "Arrangements without repetition: A({n},{p}) = {n}!/({n}-{p})! = {v}",
    },
    "arr_rep": {
        "fr": "Arrangements avec répétition : {n}^{p} = {v}",
        "en": "Arrangements with repetition: {n}^{p} = {v}",
    },
    "perm": {
        "fr": "Permutations de {n} éléments : {n}! = {v}",
        "en": "Permutations of {n} items: {n}! = {v}",
    },
    "perm_rep": {
        "fr": "Permutations avec répétition : {n}!/({den}) = {v}",
        "en": "Permutations with repetition: {n}!/({den}) = {v}",
    },
    "comb_norep": {
        "fr": "Combinaisons sans répétition : C({n},{p}) = {n}!/({p}!({n}-{p})!) = {v}",
        "en": "Combinations without repetition: C({n},{p}) = {n}!/({p}!({n}-{p})!) = {v}",
    },
    "comb_rep": {
        "fr": "Combinaisons avec répétition : C({n}+{p}-1,{p}) = {v}",
        "en": "Combinations with repetition: C({n}+{p}-1,{p}) = {v}",
    },
    "multinomial": {
        "fr": "Coefficient multinomial : {n}!/({den}) = {v}",
        "en": "Multinomial coefficient: {n}!/({den}) = {v}",
    },
    "incl_excl": {
        "fr": "Inclusion-exclusion : {expr} = {v}",
        "en": "Inclusion-exclusion: {expr} = {v}",
    },
    # spaces / events
    "space": {
        "fr": "Univers Ω ({kind}) : {size} issues, {eq}",
        "en": "Sample space Ω ({kind}): {size} outcomes, {eq}",
    },
    "equi": {"fr": "équiprobables", "en": "equally likely"},
    "weighted": {"fr": "pondérées", "en": "weighted"},
    "event": {
        "fr": "Événement {name} : {k} issues favorables",
        "en": "Event {name}: {k} favourable outcomes",
    },
    "setop": {"fr": "{op} : {k} issues", "en": "{op}: {k} outcomes"},
    "prob_equi": {
        "fr": "Équiprobabilité : P = card(A)/card(Ω) = {k}/{n} = {v}",
        "en": "Equally likely outcomes: P = |A|/|Ω| = {k}/{n} = {v}",
    },
    "prob_sum": {
        "fr": "P(A) = somme des probabilités des issues de A = {v}",
        "en": "P(A) = sum of the probabilities of the outcomes in A = {v}",
    },
    # rules
    "cond": {
        "fr": "P(A|B) = P(A∩B)/P(B) = {ab}/{b} = {v}",
        "en": "P(A|B) = P(A∩B)/P(B) = {ab}/{b} = {v}",
    },
    "total": {
        "fr": "Probabilités totales : P(B) = Σ P(B|A_i)P(A_i) = {expr} = {v}",
        "en": "Total probability: P(B) = Σ P(B|A_i)P(A_i) = {expr} = {v}",
    },
    "bayes": {
        "fr": "Bayes : P(A_{i}|B) = P(B|A_{i})P(A_{i})/P(B) = {num}/{den} = {v}",
        "en": "Bayes: P(A_{i}|B) = P(B|A_{i})P(A_{i})/P(B) = {num}/{den} = {v}",
    },
    "indep_yes": {
        "fr": "P(A)P(B) = {pa}×{pb} = {prod} = P(A∩B) : A et B sont indépendants",
        "en": "P(A)P(B) = {pa}×{pb} = {prod} = P(A∩B): A and B are independent",
    },
    "indep_no": {
        "fr": "P(A)P(B) = {pa}×{pb} = {prod} ≠ P(A∩B) = {pab} : A et B ne sont pas indépendants",
        "en": "P(A)P(B) = {pa}×{pb} = {prod} ≠ P(A∩B) = {pab}: A and B are not independent",
    },
    # discrete rv
    "rv": {"fr": "Loi de {name} : {law}", "en": "Distribution of {name}: {law}"},
    "pmf": {"fr": "P({name} {q}) = {v}", "en": "P({name} {q}) = {v}"},
    "cdf": {"fr": "F({x}) = P({name} ≤ {x}) = {v}", "en": "F({x}) = P({name} ≤ {x}) = {v}"},
    "esp": {
        "fr": "E({name}) = Σ x·P({name}=x) = {expr} = {v}",
        "en": "E({name}) = Σ x·P({name}=x) = {expr} = {v}",
    },
    "moment": {"fr": "E({name}^{k}) = {v}", "en": "E({name}^{k}) = {v}"},
    "cmoment": {"fr": "E[({name}-E({name}))^{k}] = {v}", "en": "E[({name}-E({name}))^{k}] = {v}"},
    "var": {
        "fr": "V({name}) = E({name}²) - E({name})² = {m2} - ({m1})² = {v}",
        "en": "V({name}) = E({name}²) - E({name})² = {m2} - ({m1})² = {v}",
    },
    "std": {"fr": "σ({name}) = √V({name}) = {v}", "en": "σ({name}) = √V({name}) = {v}"},
    "sum_indep": {
        "fr": "Loi de la somme (indépendance supposée) : P(X+Y=z) = Σ P(X=x)P(Y=z-x)",
        "en": "Law of the sum (independence assumed): P(X+Y=z) = Σ P(X=x)P(Y=z-x)",
    },
    "prod_indep": {
        "fr": "Loi du produit (indépendance supposée) : P(XY=z) = Σ_{{xy=z}} P(X=x)P(Y=y)",
        "en": "Law of the product (independence assumed): P(XY=z) = Σ_{{xy=z}} P(X=x)P(Y=y)",
    },
    "fn": {
        "fr": "Loi de Y = {expr} : on regroupe les x de même image",
        "en": "Law of Y = {expr}: group the x with the same image",
    },
    # joint
    "marg": {
        "fr": "Loi marginale de {var} : somme sur l'autre variable",
        "en": "Marginal of {var}: sum over the other variable",
    },
    "condlaw": {
        "fr": "Loi de {var} sachant {cond} : P(.,{cond})/P({cond})",
        "en": "Law of {var} given {cond}: P(.,{cond})/P({cond})",
    },
    "cov": {
        "fr": "Cov(X,Y) = E(XY) - E(X)E(Y) = {exy} - {ex}×{ey} = {v}",
        "en": "Cov(X,Y) = E(XY) - E(X)E(Y) = {exy} - {ex}×{ey} = {v}",
    },
    "corr": {
        "fr": "ρ(X,Y) = Cov(X,Y)/(σ(X)σ(Y)) = {v}",
        "en": "ρ(X,Y) = Cov(X,Y)/(σ(X)σ(Y)) = {v}",
    },
    "jindep_yes": {
        "fr": "P(X=x,Y=y) = P(X=x)P(Y=y) pour tout (x,y) : X et Y indépendantes",
        "en": "P(X=x,Y=y) = P(X=x)P(Y=y) for all (x,y): X and Y are independent",
    },
    "jindep_no": {
        "fr": "P(X={x},Y={y}) = {pxy} ≠ P(X={x})P(Y={y}) = {prod} : X et Y ne sont pas indépendantes",
        "en": "P(X={x},Y={y}) = {pxy} ≠ P(X={x})P(Y={y}) = {prod}: X and Y are not independent",
    },
    # named laws
    "law": {"fr": "{X} suit la loi {law}", "en": "{X} follows the {law} distribution"},
    "formula": {"fr": "Formule : {f}", "en": "Formula: {f}"},
    "lawq": {"fr": "P({X} {q}) = {v}", "en": "P({X} {q}) = {v}"},
    "complement": {
        "fr": "Par le complémentaire : P({X} {q}) = 1 - P({X} {cq})",
        "en": "By the complement: P({X} {q}) = 1 - P({X} {cq})",
    },
    "lawmom": {"fr": "E({X}) = {e}, V({X}) = {v}", "en": "E({X}) = {e}, V({X}) = {v}"},
    "poisson_approx": {
        "fr": "Approximation de B({n},{p}) par P(λ) avec λ = np = {lam}",
        "en": "Approximating B({n},{p}) by Poisson(λ) with λ = np = {lam}",
    },
    "poisson_warn": {
        "fr": "Conditions usuelles (n > 30, p ≤ 0,1, np < 15) non vérifiées : approximation peu fiable",
        "en": "Usual conditions (n > 30, p ≤ 0.1, np < 15) not met: the approximation may be poor",
    },
    # continuous
    "density_ok": {
        "fr": "f ≥ 0 sur le support et ∫ f = {v}",
        "en": "f ≥ 0 on the support and ∫ f = {v}",
    },
    "const": {
        "fr": "∫ f = {integral} = 1 donne {c} = {v}",
        "en": "∫ f = {integral} = 1 gives {c} = {v}",
    },
    "interval": {
        "fr": "P({a} ≤ X ≤ {b}) = ∫_{a}^{b} f(x) dx = {v}",
        "en": "P({a} ≤ X ≤ {b}) = ∫_{a}^{b} f(x) dx = {v}",
    },
    "ccdf": {"fr": "F({x}) = ∫_-∞^{x} f(t) dt = {v}", "en": "F({x}) = ∫_-∞^{x} f(t) dt = {v}"},
    "quantile": {"fr": "On résout F(q) = {p} : q = {v}", "en": "Solve F(q) = {p}: q = {v}"},
    "cesp": {"fr": "E(X) = ∫ x f(x) dx = {v}", "en": "E(X) = ∫ x f(x) dx = {v}"},
    "cvar": {
        "fr": "V(X) = E(X²) - E(X)² = {m2} - ({m1})² = {v}",
        "en": "V(X) = E(X²) - E(X)² = {m2} - ({m1})² = {v}",
    },
    "standardize": {
        "fr": "Centrage-réduction : Z = (X - μ)/σ = ({x} - {mu})/{sigma} = {z}, Φ({z}) ≈ {phi}",
        "en": "Standardization: Z = (X - μ)/σ = ({x} - {mu})/{sigma} = {z}, Φ({z}) ≈ {phi}",
    },
    "memoryless": {
        "fr": "Absence de mémoire : P(X > s+t | X > s) = P(X > t)",
        "en": "Memorylessness: P(X > s+t | X > s) = P(X > t)",
    },
    # limits
    "napprox": {
        "fr": "Approximation normale : {law} ≈ N(μ = {mu}, σ² = {var})",
        "en": "Normal approximation: {law} ≈ N(μ = {mu}, σ² = {var})",
    },
    "cc": {
        "fr": "Correction de continuité : {orig} devient {new}",
        "en": "Continuity correction: {orig} becomes {new}",
    },
    "napprox_warn": {
        "fr": "Conditions np ≥ 5 et n(1-p) ≥ 5 non vérifiées : approximation peu fiable",
        "en": "Conditions np ≥ 5 and n(1-p) ≥ 5 not met: the approximation may be poor",
    },
    "cheb": {
        "fr": "Bienaymé-Tchebychev : P(|X - {m}| ≥ {eps}) ≤ V(X)/ε² = {var}/{eps}² = {v}",
        "en": "Chebyshev: P(|X - {m}| ≥ {eps}) ≤ Var(X)/ε² = {var}/{eps}² = {v}",
    },
    "sim": {
        "fr": "Simulation : {n} tirages (graine {seed}), fréquence {f} (valeur exacte {v})",
        "en": "Simulation: {n} draws (seed {seed}), frequency {f} (exact value {v})",
    },
}


def step(key: str, **kw: Any) -> str:
    kw = {k: (exact(v) if isinstance(v, sp.Basic) else v) for k, v in kw.items()}
    return T[key][LANG.get()].format(**kw)
