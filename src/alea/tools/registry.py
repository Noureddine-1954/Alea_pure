"""Tool registry: name -> (args model, engine call). Produces OpenAI-style tool definitions."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import sympy as sp

from alea.engine import continuous as C
from alea.engine import counting as K
from alea.engine import discrete as D
from alea.engine import joint as J
from alea.engine import laws_continuous as LC
from alea.engine import laws_discrete as LD
from alea.engine import limits as LIM
from alea.engine import rules as RU
from alea.engine import simulate as SIM
from alea.engine import spaces as SP
from alea.engine.steps import Result, decimal, exact, to_sympy
from alea.tools import schemas as S
from alea.tools.errors import ToolError
from alea.tools.store import Store
from alea.viz import common as VC
from alea.viz import convergence as VCONV
from alea.viz import distributions as VD
from alea.viz import joint as VJ
from alea.viz import tree as VT
from alea.viz import venn as VV


@dataclass
class Context:
    store: Store = field(default_factory=Store)
    lang: str = "fr"
    fig_dir: Path = Path("runs/figures")
    search: Callable[[str, int], list[dict]] | None = None  # course search, UI only


@dataclass
class Tool:
    name: str
    group: str
    description: str
    args: type[S.Args]
    fn: Callable[[Any, Context], Any]
    ui_only: bool = False


TOOLS: dict[str, Tool] = {}


def tool(name: str, group: str, description: str, args: type[S.Args], ui_only: bool = False):
    def deco(fn):
        TOOLS[name] = Tool(name, group, description, args, fn, ui_only)
        return fn

    return deco


# ---------------- counting
tool("factorial", "counting", "n! (number of orderings of n items)", S.FactorialArgs)(
    lambda a, c: K.factorial(a.n)
)
tool(
    "arrangements",
    "counting",
    "ordered selections of p items among n: n!/(n-p)!, or n^p with repetition",
    S.NPArgs,
)(lambda a, c: K.arrangements(a.n, a.p, a.repetition))
tool(
    "permutations",
    "counting",
    "orderings of n items; with counts, anagrams with repeated items n!/(n1!n2!...)",
    S.PermutationsArgs,
)(lambda a, c: K.permutations(a.n, a.counts))
tool(
    "combinations",
    "counting",
    "unordered selections of p items among n: C(n,p); with repetition C(n+p-1,p)",
    S.NPArgs,
)(lambda a, c: K.combinations(a.n, a.p, a.repetition))
tool(
    "multinomial", "counting", "ways to split n items into groups of given sizes", S.MultinomialArgs
)(lambda a, c: K.multinomial(a.n, a.parts))
tool(
    "inclusion_exclusion",
    "counting",
    "size (or probability) of the union of 2 or 3 sets",
    S.InclusionExclusionArgs,
)(lambda a, c: K.inclusion_exclusion(a.sizes))


# ---------------- spaces and events
@tool(
    "make_space",
    "spaces",
    "build a finite sample space (dice, coins, cards, urn, custom) to enumerate",
    S.MakeSpaceArgs,
)
def _make_space(a, c):
    return SP.make_space(a.kind, a.params, a.weights)


@tool(
    "make_event",
    "spaces",
    "define an event in a space by outcomes or by a predicate",
    S.MakeEventArgs,
)
def _make_event(a, c):
    return SP.make_event(c.store.get(a.space_id, SP.Space), a.outcomes, a.predicate, a.name)


@tool("set_op", "spaces", "union, intersection, difference or complement of events", S.SetOpArgs)
def _set_op(a, c):
    b = c.store.get(a.b, SP.Event) if a.b else None
    return SP.set_op(a.op, c.store.get(a.a, SP.Event), b)


tool("prob_event", "spaces", "probability of an event", S.EventIdArgs)(
    lambda a, c: SP.prob_event(c.store.get(a.event_id, SP.Event))
)

# ---------------- rules
tool("conditional_prob", "rules", "P(A|B) = P(A and B)/P(B)", S.ConditionalArgs)(
    lambda a, c: RU.conditional_prob(a.p_ab, a.p_b)
)
tool("total_probability", "rules", "P(B) = sum P(B|A_i)P(A_i) over a partition", S.PartitionArgs)(
    lambda a, c: RU.total_probability(a.priors, a.likelihoods)
)
tool("bayes", "rules", "posterior P(A_i|B) by Bayes' formula", S.BayesArgs)(
    lambda a, c: RU.bayes(a.priors, a.likelihoods, a.target)
)
tool("check_independence", "rules", "test P(A and B) = P(A)P(B)", S.IndependenceArgs)(
    lambda a, c: RU.check_independence(a.p_a, a.p_b, a.p_ab)
)

# ---------------- discrete variables
tool(
    "make_rv",
    "discrete",
    "discrete random variable from a table of values and probabilities",
    S.MakeRvArgs,
)(lambda a, c: D.make_rv(a.values, a.probs, a.name))


@tool(
    "rv_from_space",
    "discrete",
    "random variable defined on the outcomes of a space (e.g. sum of dice)",
    S.RvFromSpaceArgs,
)
def _rv_from_space(a, c):
    return D.rv_from_space(c.store.get(a.space_id, SP.Space), a.mapping, a.name)


tool("rv_from_function", "discrete", "law of Y = g(X) for a discrete X", S.RvFromFunctionArgs)(
    lambda a, c: D.rv_from_function(c.store.get(a.rv_id, D.DiscreteRV), a.expression, a.name)
)
tool(
    "pmf",
    "discrete",
    "P(X = a), P(X <= a), ... or P(a <= X <= b) for a discrete variable",
    S.PmfArgs,
)(lambda a, c: D.pmf(c.store.get(a.rv_id, D.DiscreteRV), a.op, a.a, a.b))
tool("cdf", "discrete", "F(x) = P(X <= x) for a discrete variable", S.CdfArgs)(
    lambda a, c: D.cdf(c.store.get(a.rv_id, D.DiscreteRV), a.x)
)
tool("expectation", "discrete", "E(X) of a discrete variable", S.RvIdArgs)(
    lambda a, c: D.expectation(c.store.get(a.rv_id, D.DiscreteRV))
)
tool("variance", "discrete", "V(X) = E(X^2) - E(X)^2 of a discrete variable", S.RvIdArgs)(
    lambda a, c: D.variance(c.store.get(a.rv_id, D.DiscreteRV))
)
tool("std", "discrete", "standard deviation of a discrete variable", S.RvIdArgs)(
    lambda a, c: D.std(c.store.get(a.rv_id, D.DiscreteRV))
)
tool(
    "moment", "discrete", "moment E(X^k), or central moment, of a discrete variable", S.MomentArgs
)(lambda a, c: D.moment(c.store.get(a.rv_id, D.DiscreteRV), a.k, a.central))
tool("sum_independent", "discrete", "law of X + Y for independent discrete X, Y", S.TwoRvArgs)(
    lambda a, c: D.sum_independent(
        c.store.get(a.a, D.DiscreteRV), c.store.get(a.b, D.DiscreteRV), a.name
    )
)
tool("product_independent", "discrete", "law of X * Y for independent discrete X, Y", S.TwoRvArgs)(
    lambda a, c: D.product_independent(
        c.store.get(a.a, D.DiscreteRV), c.store.get(a.b, D.DiscreteRV), a.name
    )
)

# ---------------- joint laws
tool("make_joint", "joint", "joint law table of a discrete pair (X, Y)", S.MakeJointArgs)(
    lambda a, c: J.make_joint(a.x_values, a.y_values, a.table)
)
tool("marginal", "joint", "marginal law of X or Y", S.MarginalArgs)(
    lambda a, c: J.marginal(c.store.get(a.joint_id, J.Joint), a.variable)
)
tool(
    "conditional_law",
    "joint",
    "law of one variable given a value of the other",
    S.ConditionalLawArgs,
)(lambda a, c: J.conditional_law(c.store.get(a.joint_id, J.Joint), a.variable, a.given_value))
tool("covariance", "joint", "Cov(X,Y) = E(XY) - E(X)E(Y)", S.JointIdArgs)(
    lambda a, c: J.covariance(c.store.get(a.joint_id, J.Joint))
)
tool("correlation", "joint", "correlation coefficient of X and Y", S.JointIdArgs)(
    lambda a, c: J.correlation(c.store.get(a.joint_id, J.Joint))
)
tool(
    "joint_independent", "joint", "test independence of X and Y from the joint table", S.JointIdArgs
)(lambda a, c: J.joint_independent(c.store.get(a.joint_id, J.Joint)))

# ---------------- named discrete laws
tool(
    "law_prob",
    "laws_discrete",
    "probability for a named discrete law (binomial, Poisson, ...)",
    S.LawProbArgs,
)(lambda a, c: LD.law_prob(a.law, a.params, a.op, a.k, a.k2))
tool("law_moments", "laws_discrete", "mean and variance of a named discrete law", S.LawMomentsArgs)(
    lambda a, c: LD.law_moments(a.law, a.params)
)
tool(
    "poisson_approx_binomial",
    "laws_discrete",
    "approximate a binomial probability by Poisson(np)",
    S.PoissonApproxArgs,
)(lambda a, c: LD.poisson_approx_binomial(a.n, a.p, a.k, a.op))


@tool(
    "law_to_rv",
    "laws_discrete",
    "store a finite named discrete law as a variable (for tables, plots, sums)",
    S.LawToRvArgs,
)
def _law_to_rv(a, c):
    rv = LD.make_law(a.law, a.params).to_rv(a.name)
    return Result(sp.Integer(len(rv.law)), [], obj=rv)


# ---------------- continuous
tool(
    "make_density",
    "continuous",
    "continuous variable from a (piecewise) density; checks f >= 0 and integral 1",
    S.MakeDensityArgs,
)(lambda a, c: C.make_density([p.model_dump() for p in a.pieces], a.name))
tool(
    "find_constant",
    "continuous",
    "constant that makes f a density (integral = 1)",
    S.FindConstantArgs,
)(lambda a, c: C.find_constant([p.model_dump() for p in a.pieces], a.constant))
tool("prob_interval", "continuous", "P(a <= X <= b) for a density variable", S.IntervalArgs)(
    lambda a, c: C.prob_interval(c.store.get(a.rv_id, C.ContinuousRV), a.a, a.b)
)
tool("cdf_continuous", "continuous", "F(x) for a density variable", S.AtArgs)(
    lambda a, c: C.cdf_continuous(c.store.get(a.rv_id, C.ContinuousRV), a.x)
)
tool("quantile", "continuous", "q such that F(q) = p for a density variable", S.QuantileArgs)(
    lambda a, c: C.quantile(c.store.get(a.rv_id, C.ContinuousRV), a.p)
)
tool("expectation_continuous", "continuous", "E(X) = integral of x f(x)", S.RvIdArgs)(
    lambda a, c: C.expectation_continuous(c.store.get(a.rv_id, C.ContinuousRV))
)
tool("variance_continuous", "continuous", "V(X) for a density variable", S.RvIdArgs)(
    lambda a, c: C.variance_continuous(c.store.get(a.rv_id, C.ContinuousRV))
)

# ---------------- named continuous laws
tool(
    "law_prob_continuous",
    "laws_continuous",
    "probability for a named continuous law (normal, exponential, ...)",
    S.LawProbContArgs,
)(lambda a, c: LC.law_prob_continuous(a.law, a.params, a.op, a.a, a.b))
tool(
    "law_moments_continuous",
    "laws_continuous",
    "mean and variance of a named continuous law",
    S.LawMomentsContArgs,
)(lambda a, c: LC.law_moments_continuous(a.law, a.params))
tool(
    "law_quantile_continuous",
    "laws_continuous",
    "quantile of a named continuous law",
    S.LawQuantileContArgs,
)(lambda a, c: LC.law_quantile_continuous(a.law, a.params, a.p))
tool(
    "standardize_normal",
    "laws_continuous",
    "z = (x - mu)/sigma and Phi(z) to 4 decimals, as read in the course table",
    S.StandardizeArgs,
)(lambda a, c: LC.standardize_normal(a.x, a.mu, a.sigma))
tool(
    "exponential_memoryless",
    "laws_continuous",
    "P(X > s+t | X > s) for X ~ E(lam)",
    S.MemorylessArgs,
)(lambda a, c: LC.memoryless_check(a.lam, a.s, a.t))

# ---------------- limits
tool(
    "normal_approx",
    "limits",
    "normal approximation of a binomial or Poisson probability, with continuity correction",
    S.NormalApproxArgs,
)(lambda a, c: LIM.normal_approx(a.law, a.params, a.op, a.k, a.k2, a.continuity_correction))
tool(
    "chebyshev_bound",
    "limits",
    "Chebyshev bound P(|X - mean| >= eps) <= variance/eps^2",
    S.ChebyshevArgs,
)(lambda a, c: LIM.chebyshev_bound(a.mean, a.variance, a.eps, a.k))


# ---------------- simulation
@tool(
    "simulate",
    "simulation",
    "Monte Carlo check: empirical frequency (event, law) or mean (variable) next to the exact value",
    S.SimulateArgs,
)
def _simulate(a, c):
    if a.target_id:
        obj = c.store.get(a.target_id, SP.Event, D.DiscreteRV)
        if isinstance(obj, SP.Event):
            return SIM.simulate_event(obj, a.n, a.seed)
        return SIM.simulate_rv(obj, a.n, a.seed)
    if not (a.law and a.params is not None and a.op and a.a is not None):
        raise ToolError("give target_id, or law + params + op + a")
    return SIM.simulate_law(a.law, a.params, a.op, a.a, a.n, a.seed, a.b)


# ---------------- visuals
DISCRETE_LAWS = {
    "bernoulli",
    "binomial",
    "geometric",
    "hypergeometric",
    "poisson",
    "uniform_discrete",
}


def _shade(a):
    if a.shade is None:
        return None
    if len(a.shade) != 2:
        raise ToolError("shade must be [a, b]")
    lo, hi = (
        float(to_sympy(v))
        if str(v) not in ("-oo", "oo")
        else (float("-inf") if str(v) == "-oo" else float("inf"))
        for v in a.shade
    )
    return [lo, hi]


@tool(
    "plot_distribution",
    "visuals",
    "draw the PMF, PDF or CDF of a variable or a named law",
    S.PlotDistributionArgs,
)
def _plot_distribution(a, c):
    shade = _shade(a)
    if a.rv_id:
        obj = c.store.get(a.rv_id, D.DiscreteRV, C.ContinuousRV)
        title = obj.name
    elif a.law and a.params is not None:
        if a.law in DISCRETE_LAWS:
            L = LD.make_law(a.law, a.params)
            hi = L.hi
            if hi == sp.oo:  # truncate the tail at 1e-4
                hi, acc = L.lo, sp.Integer(0)
                while float(acc) < 0.9999 and hi < L.lo + 200:
                    acc += L.pmf(hi)
                    hi += 1
                hi -= 1
            obj = D.DiscreteRV({sp.Integer(k): L.pmf(k) for k in range(L.lo, int(hi) + 1)}, L.label)
        else:
            obj = LC.make_claw(a.law, a.params)
        title = obj.label if hasattr(obj, "label") else obj.name
    else:
        raise ToolError("give rv_id, or law + params")
    if isinstance(obj, D.DiscreteRV):
        if a.kind == "pdf":
            raise ToolError("a discrete variable has a PMF, not a PDF: use kind 'pmf' or 'cdf'")
        pts = [(float(x), float(p)) for x, p in obj.items()]
        if a.kind == "cdf":
            return VD.plot_cdf_discrete(pts, title, c.fig_dir)
        return VD.plot_pmf(pts, title, c.fig_dir, shade)
    if a.kind == "pmf":
        raise ToolError("a continuous variable has a PDF, not a PMF: use kind 'pdf' or 'cdf'")
    if isinstance(obj, LC.CLaw):
        m = float(sp.N(obj.mean)) if obj.mean.is_finite else 0.0
        sd = float(sp.N(sp.sqrt(obj.var))) if obj.var.is_finite else 3.0
        lo = float(obj.lo) if obj.lo.is_finite else m - 4 * sd
        hi = float(obj.hi) if obj.hi.is_finite else m + 4 * sd
        if obj.lo.is_finite and obj.hi == sp.oo:
            hi = m + 5 * sd
        dens = sp.Piecewise((obj.pdf, (C.x >= obj.lo) & (C.x <= obj.hi)), (0, True))
    else:
        lo = float(obj.lo) if obj.lo.is_finite else float(obj.hi) - 10
        hi = float(obj.hi) if obj.hi.is_finite else float(obj.lo) + 10
        dens = obj.density()
    span = hi - lo
    lo, hi = lo - 0.1 * span, hi + 0.1 * span
    return VD.plot_curve(dens, C.x, lo, hi, title, c.fig_dir, a.kind, shade)


def _check_tree(nodes: list[S.TreeNode], path: str = "root") -> None:
    ps = [n.p for n in nodes]
    if nodes and all(p is not None for p in ps):
        tot = sp.nsimplify(sum(to_sympy(p) for p in ps))
        if tot != 1:
            raise ToolError(
                f"children of {path} have probabilities summing to {sp.sstr(tot)}, expected 1"
            )
    for n in nodes:
        if n.p is not None and not (0 <= to_sympy(n.p) <= 1):
            raise ToolError(f"branch {n.label!r} has probability {n.p} outside [0, 1]")
        _check_tree(n.children, n.label)


def _tree_dict(n: S.TreeNode) -> dict:
    return {"label": n.label, "p": n.p, "children": [_tree_dict(k) for k in n.children]}


@tool(
    "plot_tree",
    "visuals",
    "draw a probability tree; each node's children must sum to 1",
    S.PlotTreeArgs,
)
def _plot_tree(a, c):
    _check_tree(a.stages)
    return VT.plot_tree(
        {"label": "", "children": [_tree_dict(n) for n in a.stages]}, a.title, c.fig_dir
    )


@tool(
    "plot_venn",
    "visuals",
    "draw a Venn diagram of 2 or 3 sets from their sizes or probabilities",
    S.PlotVennArgs,
)
def _plot_venn(a, c):
    union = K.inclusion_exclusion(a.sizes).value  # validates sizes
    names = sorted(k for k in a.sizes if "&" not in k)
    v = {k: to_sympy(x) for k, x in a.sizes.items()}

    def g(*ks):
        for k in v:
            if sorted(k.split("&")) == sorted(ks):
                return v[k]
        return sp.Integer(0)

    regions: dict[str, str] = {}
    if len(names) == 2:
        A, B = names
        regions = {A: g(A) - g(A, B), B: g(B) - g(A, B), f"{A}&{B}": g(A, B)}
    else:
        A, B, Cn = names
        t = g(A, B, Cn)
        ab, ac, bc = g(A, B) - t, g(A, Cn) - t, g(B, Cn) - t
        regions = {
            A: g(A) - ab - ac - t,
            B: g(B) - ab - bc - t,
            Cn: g(Cn) - ac - bc - t,
            f"{A}&{B}": ab,
            f"{A}&{Cn}": ac,
            f"{B}&{Cn}": bc,
            f"{A}&{B}&{Cn}": t,
        }
    if any(r < 0 for r in regions.values()):
        raise ToolError("inconsistent sizes: a region of the diagram would be negative")
    outside = None
    if a.total is not None:
        out = to_sympy(a.total) - union
        if out < 0:
            raise ToolError(f"total {a.total} is smaller than the union {sp.sstr(union)}")
        outside = sp.sstr(out)
    return VV.plot_venn(
        names, {k: sp.sstr(r) for k, r in regions.items()}, a.title, c.fig_dir, outside
    )


@tool("plot_joint", "visuals", "draw the joint table of (X, Y) as a heatmap", S.PlotJointArgs)
def _plot_joint(a, c):
    jt = c.store.get(a.joint_id, J.Joint)
    return VJ.plot_joint(
        jt.xs,
        jt.ys,
        [[float(p) for p in r] for r in jt.table],
        [[sp.sstr(p) for p in r] for r in jt.table],
        a.title,
        c.fig_dir,
    )


@tool(
    "plot_convergence",
    "visuals",
    "draw the running frequency of a simulation against the exact value",
    S.PlotConvergenceArgs,
)
def _plot_convergence(a, c):
    sim = c.store.get(a.sim_id, SIM.Simulation)
    ex = float(sp.N(sim.exact)) if sim.exact is not None else None
    return VCONV.plot_convergence(sim.checkpoints, sim.running, ex, a.title or sim.label, c.fig_dir)


# ---------------- course search (UI only, never offered during the experiment)
@tool(
    "search_course",
    "course",
    "search the course slides; returns chunk ids and text",
    S.SearchCourseArgs,
    ui_only=True,
)
def _search_course(a, c):
    if c.search is None:
        raise ToolError("course search is not available in this session")
    if not 1 <= a.k <= 10:
        raise ToolError(f"k must be in 1..10, got {a.k}")
    return {"results": c.search(a.query, a.k)}


# ---------------- formatting
def _summary(obj: Any) -> dict[str, Any]:
    if isinstance(obj, SP.Space):
        return {"size": len(obj), "first_outcomes": [[str(v) for v in o] for o in obj.outcomes[:5]]}
    if isinstance(obj, SP.Event):
        return {
            "size": len(obj.idx),
            "outcomes": [[str(v) for v in o] for o in obj.outcomes()[:12]],
        }
    if isinstance(obj, D.DiscreteRV):
        items = obj.items()
        law = {exact(x): exact(p) for x, p in items[:30]}
        return {"law": law} | ({"truncated": True} if len(items) > 30 else {})
    if isinstance(obj, C.ContinuousRV):
        return {"density": exact(obj.density())}
    if isinstance(obj, J.Joint):
        return {"x": [exact(v) for v in obj.xs], "y": [exact(v) for v in obj.ys]}
    return {}


def format_result(out: Any, ctx: Context) -> dict[str, Any]:
    if isinstance(out, VC.Figure):
        return {"figure": out.to_dict(), "caption": out.caption}
    if isinstance(out, dict):
        return out
    d = out.to_dict()
    if out.obj is not None:
        oid = ctx.store.put(out.obj)
        d["object_id"] = oid
        d.update(_summary(out.obj))
    return d


__all__ = ["TOOLS", "Context", "Tool", "format_result", "decimal"]
