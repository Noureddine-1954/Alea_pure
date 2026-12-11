"""Pydantic argument models for every tool. JSON schemas are generated from these."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Num = Annotated[int | float | str, Field(description="number or exact string like '1/3'")]
Prob = Annotated[int | float | str, Field(description="probability in [0,1], e.g. 0.25 or '1/4'")]
Id = Annotated[str, Field(description="object id returned by an earlier tool, e.g. 'rv_1'")]
Cmp = Literal["=", "<=", ">=", "<", ">", "between"]


class Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---- counting
class FactorialArgs(Args):
    n: int = Field(description="integer 0..1000")


class NPArgs(Args):
    n: int = Field(description="number of available items")
    p: int = Field(description="number of items chosen")
    repetition: bool = Field(False, description="true if an item can be used more than once")


class PermutationsArgs(Args):
    n: int | None = Field(None, description="number of distinct items (omit if counts given)")
    counts: list[int] | None = Field(
        None, description="multiplicity of each repeated item, e.g. [1,2,2] for ABBCC"
    )


class MultinomialArgs(Args):
    n: int = Field(description="total number of items")
    parts: list[int] = Field(description="group sizes, summing to n")


class InclusionExclusionArgs(Args):
    sizes: dict[str, Num] = Field(
        description="sizes or probabilities; keys 'A','B','C','A&B','A&C','B&C','A&B&C'"
    )


# ---- spaces and events
class MakeSpaceArgs(Args):
    kind: Literal["die", "coins", "cards", "urn", "custom"]
    params: dict[str, Any] = Field(
        default_factory=dict,
        description="die:{n,faces}; coins:{n,labels}; cards:{deck:32|52,draw,ordered}; "
        "urn:{balls:{color:count},draws,replacement,ordered}; custom:{outcomes:[...]}",
    )
    weights: list[Num] | None = Field(
        None,
        description="per-face (die/coins) or per-outcome (custom) probabilities; omit if equally likely",
    )


class MakeEventArgs(Args):
    space_id: Id
    outcomes: list[Any] | None = Field(None, description="explicit outcomes, e.g. [[1,6],[6,1]]")
    predicate: dict[str, Any] | None = Field(
        None,
        description="one of {sum|product|max|min:{op,value}}, {count:{of,op,value}}, {contains:X}, "
        "{position:{index,op,value}}, {distinct:true}, {all_equal:true}, {and:[..]}, {or:[..]}, {not:{..}}",
    )
    name: str = "A"


class SetOpArgs(Args):
    op: Literal["union", "inter", "diff", "complement"]
    a: Id
    b: Id | None = Field(None, description="second event (not needed for complement)")


class EventIdArgs(Args):
    event_id: Id


# ---- rules
class ConditionalArgs(Args):
    p_ab: Prob = Field(description="P(A and B)")
    p_b: Prob = Field(description="P(B)")


class PartitionArgs(Args):
    priors: list[Prob] = Field(description="P(A_i) for a partition A_1..A_k, summing to 1")
    likelihoods: list[Prob] = Field(description="P(B | A_i), same order")


class BayesArgs(PartitionArgs):
    target: int = Field(
        0, description="index i (0-based) of the cause A_i whose posterior P(A_i|B) is wanted"
    )


class IndependenceArgs(Args):
    p_a: Prob
    p_b: Prob
    p_ab: Prob = Field(description="P(A and B)")


# ---- discrete variables
class MakeRvArgs(Args):
    values: list[Num]
    probs: list[Prob]
    name: str = "X"


class RvFromSpaceArgs(Args):
    space_id: Id
    mapping: str = Field(
        description="'sum', 'max', 'min', 'product', 'count:<label>', or an expression of x1, x2, ..."
    )
    name: str = "X"


class RvFromFunctionArgs(Args):
    rv_id: Id
    expression: str = Field(description="expression of x, e.g. 'x^2 + 1'")
    name: str = "Y"


class PmfArgs(Args):
    rv_id: Id
    op: Cmp = "="
    a: Num = Field(description="value (or lower bound for between)")
    b: Num | None = Field(None, description="upper bound for between")


class CdfArgs(Args):
    rv_id: Id
    x: Num


class RvIdArgs(Args):
    rv_id: Id


class MomentArgs(Args):
    rv_id: Id
    k: int = Field(description="order k >= 1")
    central: bool = False


class TwoRvArgs(Args):
    a: Id
    b: Id
    name: str = "S"


# ---- joint
class MakeJointArgs(Args):
    x_values: list[Num]
    y_values: list[Num]
    table: list[list[Prob]] = Field(description="table[i][j] = P(X=x_values[i], Y=y_values[j])")


class MarginalArgs(Args):
    joint_id: Id
    variable: Literal["X", "Y"]


class ConditionalLawArgs(Args):
    joint_id: Id
    variable: Literal["X", "Y"] = Field(description="variable whose law is wanted")
    given_value: Num = Field(description="value of the other variable")


class JointIdArgs(Args):
    joint_id: Id


# ---- named discrete laws
DLaw = Literal[
    "bernoulli", "binomial", "geometric", "hypergeometric", "poisson", "uniform_discrete"
]
DPARAMS = "bernoulli:{p}; binomial:{n,p}; geometric:{p} (X>=1 trials); hypergeometric:{N,n,M}; poisson:{lam}; uniform_discrete:{a,b} or {n}"


class LawProbArgs(Args):
    law: DLaw
    params: dict[str, Num] = Field(description=DPARAMS)
    op: Cmp
    k: Num
    k2: Num | None = Field(None, description="upper bound for between")


class LawMomentsArgs(Args):
    law: DLaw
    params: dict[str, Num] = Field(description=DPARAMS)


class PoissonApproxArgs(Args):
    n: int
    p: Prob
    k: int
    op: Cmp = "="


class LawToRvArgs(LawMomentsArgs):
    name: str = "X"


# ---- continuous
class Piece(Args):
    expression: str = Field(description="density on this piece as an expression of x")
    a: Num = Field(description="left end, '-oo' allowed")
    b: Num = Field(description="right end, 'oo' allowed")


class MakeDensityArgs(Args):
    pieces: list[Piece] = Field(description="f is 0 outside the pieces")
    name: str = "X"


class FindConstantArgs(Args):
    pieces: list[Piece]
    constant: str = Field("c", description="name of the unknown constant in the expressions")


class IntervalArgs(Args):
    rv_id: Id
    a: Num = Field(description="'-oo' allowed")
    b: Num = Field(description="'oo' allowed")


class AtArgs(Args):
    rv_id: Id
    x: Num


class QuantileArgs(Args):
    rv_id: Id
    p: Prob


CLaw = Literal["uniform", "exponential", "normal", "gamma", "chi2", "student"]
CPARAMS = "uniform:{a,b}; exponential:{lam}; normal:{mu,sigma} (sigma = standard deviation); gamma:{a,lam}; chi2:{n}; student:{n}"


class LawProbContArgs(Args):
    law: CLaw
    params: dict[str, Num] = Field(description=CPARAMS)
    op: Cmp
    a: Num
    b: Num | None = Field(None, description="upper bound for between")


class LawMomentsContArgs(Args):
    law: CLaw
    params: dict[str, Num] = Field(description=CPARAMS)


class LawQuantileContArgs(LawMomentsContArgs):
    p: Prob


class StandardizeArgs(Args):
    x: Num
    mu: Num
    sigma: Num = Field(description="standard deviation (not the variance)")


class MemorylessArgs(Args):
    lam: Num
    s: Num
    t: Num


# ---- limits
class NormalApproxArgs(Args):
    law: Literal["binomial", "poisson"]
    params: dict[str, Num] = Field(description="binomial:{n,p}; poisson:{lam}")
    op: Cmp
    k: Num
    k2: Num | None = None
    continuity_correction: bool = True


class ChebyshevArgs(Args):
    mean: Num
    variance: Num
    eps: Num | None = Field(None, description="distance to the mean")
    k: Num | None = Field(None, description="number of standard deviations (instead of eps)")


# ---- simulation
class SimulateArgs(Args):
    target_id: Id | None = Field(None, description="event id (frequency) or rv id (running mean)")
    law: str | None = Field(None, description="named law instead of an id")
    params: dict[str, Num] | None = None
    op: Cmp | None = None
    a: Num | None = None
    b: Num | None = None
    n: int = Field(10000, description="number of draws, at most 1000000")
    seed: int = 0


# ---- visuals
class PlotDistributionArgs(Args):
    rv_id: Id | None = Field(None, description="variable id, or give law + params")
    law: str | None = None
    params: dict[str, Num] | None = None
    kind: Literal["pmf", "pdf", "cdf"] = "pmf"
    shade: list[Num] | None = Field(None, description="[a, b] range to highlight")


class TreeNode(Args):
    label: str
    p: Prob | None = Field(None, description="branch probability from the parent")
    children: list[TreeNode] = Field(default_factory=list)


class PlotTreeArgs(Args):
    stages: list[TreeNode] = Field(
        description="first-level branches; children of a node must sum to 1"
    )
    title: str = ""


class PlotVennArgs(Args):
    sizes: dict[str, Num] = Field(
        description="like inclusion_exclusion: 'A','B','A&B' (and C for three sets)"
    )
    total: Num | None = Field(None, description="size of Ω, to show the outside region")
    title: str = ""


class PlotJointArgs(Args):
    joint_id: Id
    title: str = ""


class PlotConvergenceArgs(Args):
    sim_id: Id
    title: str = ""


class SearchCourseArgs(Args):
    query: str
    k: int = Field(5, description="number of chunks, at most 10")
