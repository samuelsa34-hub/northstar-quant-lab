"""Deterministic screening, separate from model opinions. Illustrative defaults only."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Policy:
    max_drawdown:float=.05
    min_sharpe:float=1.
    min_trades:int=30
    def __post_init__(self):
        if not math.isfinite(self.max_drawdown) or not 0<self.max_drawdown<=1 or not math.isfinite(self.min_sharpe) or type(self.min_trades) is not int or self.min_trades<1: raise ValueError("policy")

def screen(case,policy=Policy()):
    checks=[]
    def add(name,passed,observed):checks.append({"check":name,"passed":bool(passed),"observed":observed})
    m=case.metrics
    add("not_synthetic",not case.synthetic,case.synthetic)
    add("non_placeholder_commit",len(set(case.code_commit))>1,case.code_commit)
    d=m.get("max_drawdown");s=m.get("sharpe");t=m.get("trades")
    add("max_drawdown",d is not None and 0<=d<=policy.max_drawdown,d)
    add("min_sharpe",s is not None and s>=policy.min_sharpe,s)
    add("min_trades",t is not None and t>=policy.min_trades and float(t).is_integer(),t)
    return {"passed":all(c["passed"] for c in checks),"checks":checks,"limits":{"max_drawdown":policy.max_drawdown,"min_sharpe":policy.min_sharpe,"min_trades":policy.min_trades},"note":"Illustrative screening only; not evidence of genuine alpha or authorization."}
