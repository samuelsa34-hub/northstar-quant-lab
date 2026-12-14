from dataclasses import dataclass
import numpy as np
import pandas as pd
from .data import validate
from .risk import Limits,RiskGate

@dataclass(frozen=True)
class Config:
    capital: float=100_000
    cost_bps: float=3
    limits: Limits=Limits()
    def __post_init__(self):
        if not np.isfinite(self.capital) or self.capital<=0 or not np.isfinite(self.cost_bps) or not 0<=self.cost_bps<10000:
            raise ValueError('configuration')

def run(frame, signals, cfg=Config()):
    """Close t signal, open t+1 fill; cash-only fractional shares; cost per turnover."""
    d=validate(frame)
    s=signals.reindex(d.index)
    if s.isna().any() or not np.isfinite(s).all() or ((s<0)|(s>1)).any(): raise ValueError('signals must be in [0,1]')
    cash=cfg.capital; qty=0.; prev=cfg.capital; desired=0.; gate=RiskGate(cfg.capital,cfg.limits); rows=[]
    rate=cfg.cost_bps/10000
    for ts,bar in d.iterrows():
        eq=cash+qty*bar.open
        w=gate.target(desired,eq,prev)
        target=w*eq/bar.open
        delta=target-qty
        if delta>0: delta=min(delta,cash/(bar.open*(1+rate)))
        fee=abs(delta)*bar.open*rate
        cash-=delta*bar.open+fee; qty+=delta
        close_eq=cash+qty*bar.close
        desired=gate.target(float(s.loc[ts]),close_eq,prev)
        rows.append((ts,close_eq,cash,qty,delta,fee,gate.halted))
        prev=close_eq
    return pd.DataFrame(rows,columns=['date','equity','cash','quantity','trade_qty','cost','halted']).set_index('date')

def metrics(result, capital):
    eq=result.equity; r=eq.pct_change(); r.iloc[0]=eq.iloc[0]/capital-1
    sd=r.std(ddof=1)
    peak=np.maximum.accumulate(np.r_[capital,eq.to_numpy()])[1:]
    return {'return':float(eq.iloc[-1]/capital-1),'sharpe':float(np.sqrt(252)*r.mean()/sd) if pd.notna(sd) and sd>0 else None,'max_drawdown':float(max(0.,np.max(1-eq.to_numpy()/peak))),'cost':float(result.cost.sum()),'trades':int((result.trade_qty.abs()>1e-10).sum())}
