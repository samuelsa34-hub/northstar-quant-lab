"""Self-financing discrete delta hedge simulation for a short European call."""
import numpy as np
from scipy.special import ndtr
from .options import bsm


def delta_hedge(S,K,T,r,sigma_model,sigma_realized=None,steps=52,paths=5000,fee_bps=0.,seed=42):
    """Zero dividends, risk-neutral simulated spot drift, long stock hedge.
    Premium received at BSM price; cash finances hedge and accrues risk-free rate.
    Returns terminal net hedge P&L after option settlement and stock liquidation.
    """
    vol=sigma_model if sigma_realized is None else sigma_realized
    if not np.isfinite([S,K,T,r,sigma_model,vol,fee_bps]).all() or min(S,K,T,sigma_model)<=0 or min(vol,fee_bps)<0 or not 1<=steps<=10000 or not 2<=paths<=1000000: raise ValueError('Invalid hedge inputs')
    dt=T/steps; fee=fee_bps/10000; rng=np.random.default_rng(seed); spot=np.full(paths,S,float)
    def delta(s,t): return ndtr((np.log(s/K)+(r+.5*sigma_model**2)*t)/(sigma_model*np.sqrt(t)))
    shares=delta(spot,T); cash=bsm(S,K,T,r,sigma_model)-shares*spot-fee*shares*spot
    for i in range(1,steps+1):
        cash*=np.exp(r*dt); spot*=np.exp((r-.5*vol**2)*dt+vol*np.sqrt(dt)*rng.standard_normal(paths))
        if i<steps:
            new=delta(spot,T-i*dt); change=new-shares; cash-=change*spot+fee*np.abs(change)*spot; shares=new
    pnl=cash+shares*spot*(1-fee)-np.maximum(spot-K,0)
    return pnl


def hedge_summary(pnl):
    x=np.asarray(pnl,float)
    if x.ndim!=1 or len(x)<2 or not np.isfinite(x).all(): raise ValueError('Invalid P&L')
    return {'mean':float(x.mean()),'std':float(x.std(ddof=1)),'p05':float(np.quantile(x,.05)),'p50':float(np.median(x)),'p95':float(np.quantile(x,.95))}
