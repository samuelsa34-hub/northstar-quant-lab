"""Versioned DAG. Independent risk/audit reviews are never replaced by a vote."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Role:
    name:str
    task:str
    deps:tuple=()
    critical:bool=True

ROLES=(
 Role("research","Challenge economic rationale, falsifiability, data provenance and alternative hypotheses."),
 Role("equity","Inspect equity eligibility, corporate actions, borrow, liquidity, survivorship and benchmark.",("research",)),
 Role("options","Inspect applicability of option pricing, exercise, quote quality and contract assumptions; do not infer missing data.",("research",)),
 Role("backtest","Inspect causal signal timing, costs, splits, parameter selection and reproducibility.",("research",)),
 Role("portfolio","Inspect concentration, turnover, factor exposures and benchmark comparability.",("equity","options","backtest")),
 Role("execution","Inspect fill assumptions, gaps, spread, capacity and paper limitations.",("backtest",)),
 Role("risk","Independently assess downside, drawdown, prop restrictions and missing risk evidence.",("portfolio","execution")),
 Role("audit","Adversarially challenge every material claim and missing evidence. Never defer to majority.",("research","equity","options","backtest","portfolio","execution","risk")),
)
ROLE_VERSION="1.0"
def waves(roles=ROLES):
    pending={x.name:x for x in roles}; done=set()
    if len(pending)!=len(roles): raise ValueError("duplicate roles")
    while pending:
        wave=tuple(r for r in pending.values() if set(r.deps)<=done)
        if not wave: raise ValueError("cycle or unknown dependency")
        yield wave
        for r in wave: pending.pop(r.name); done.add(r.name)
