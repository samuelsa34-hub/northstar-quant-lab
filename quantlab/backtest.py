"""Close-only conservative timing: decide at t, fill at t+1 close, earn from t+1 to t+2.
The weight matrix gives target allocations; rebalanced whenever the target changes.
Not an execution simulator: adjusted closes proxy executable prices, no liquidity model.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from .data import validate

@dataclass(frozen=True)
class Config:
    capital: float=100_000.
    fee_bps: float=2.
    slippage_bps: float=5.
    borrow_bps_annual: float=300.
    max_gross: float=1.
    rebalance_daily: bool=False
    def __post_init__(self):
        vals=[self.capital,self.fee_bps,self.slippage_bps,self.borrow_bps_annual,self.max_gross]
        if not np.isfinite(vals).all() or self.capital<=0 or min(vals[1:4])<0 or not 0<self.max_gross<=1:
            raise ValueError('Invalid capital, costs or gross cap (0–1)')
        if (self.fee_bps+self.slippage_bps)/1e4>=.1: raise ValueError('Costs must be below 10%')

def run(prices, targets, config=Config()):
    p=validate(prices); w=targets.reindex(index=p.index,columns=p.columns).fillna(0.).astype(float)
    if not np.isfinite(w.to_numpy()).all(): raise ValueError('Nonfinite weights')
    if (w.abs().sum(axis=1)>config.max_gross+1e-8).any(): raise ValueError('Gross limit exceeded')
    r=p.pct_change().fillna(0).to_numpy(); target=w.shift(1).fillna(0).to_numpy()
    holdings=np.zeros(p.shape[1]); cash=config.capital; prior=np.zeros_like(holdings); rows=[]; rate=(config.fee_bps+config.slippage_bps)/1e4
    for i in range(len(p)):
        start=cash+holdings.sum(); short_cost=np.maximum(-holdings,0).sum()*config.borrow_bps_annual/1e4/252
        holdings*=1+r[i]; cash-=short_cost; pre=cash+holdings.sum(); cost=turnover=0.
        if pre<=0 or start<=0:
            rows.append((0.,-1. if start>0 else 0.,0.,0.,short_cost,0.,0.)); cash=0.; holdings[:]=0; continue
        # When allocation unchanged let positions drift, unless gross risk exceeds cap.
        changed=config.rebalance_daily or not np.allclose(target[i],prior,atol=1e-10,rtol=0) or np.abs(holdings).sum()>pre*config.max_gross+1e-8
        if changed:
            # Solve post-fee equity by bisection; new position is target * post-fee equity.
            lo,hi=0.,pre
            if pre-rate*np.abs(holdings).sum()<=0:
                rows.append((0.,-1.,0.,pre,short_cost,0.,0.)); cash=0.; holdings[:]=0; continue
            for _ in range(40):
                mid=(lo+hi)/2
                if mid+rate*np.abs(mid*target[i]-holdings).sum()>pre: hi=mid
                else: lo=mid
            post=(lo+hi)/2; new=post*target[i]; traded=np.abs(new-holdings).sum(); cost=rate*traded; turnover=traded/pre; holdings=new; cash=pre-cost-holdings.sum(); prior=target[i].copy()
        end=cash+holdings.sum(); rows.append((end,end/start-1,turnover,cost,short_cost,np.abs(holdings).sum()/end,holdings.sum()/end))
    frame=pd.DataFrame(rows,index=p.index,columns=['equity','return','turnover','trade_cost','borrow_cost','gross','net']); frame['benchmark']=config.capital*(p/p.iloc[0]).mean(axis=1); return frame
