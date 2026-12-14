"""V0.2: research-only, aligned daily panel, long/cash accounting."""
import numpy as np
import pandas as pd

def validate_panel(prices):
    p=prices.copy().astype(float)
    if p.empty or not isinstance(p.index,pd.DatetimeIndex) or not p.index.is_unique or not p.index.is_monotonic_increasing or not p.columns.is_unique:
        raise ValueError("invalid panel")
    if not np.isfinite(p).all().all() or (p<=0).any().any():
        raise ValueError("missing or nonpositive price; do not silently fill")
    return p

def cross_sectional_momentum(close, eligible, lookback=60, top=3, gross=.75):
    """Eligibility must be supplied point-in-time by caller, not today's constituents."""
    p=validate_panel(close)
    if not p.index.equals(eligible.index) or not p.columns.equals(eligible.columns) or eligible.isna().any().any() or not all(pd.api.types.is_bool_dtype(t) for t in eligible.dtypes):
        raise ValueError("eligibility must be aligned boolean mask")
    if lookback<1 or top<1 or not 0<=gross<=1: raise ValueError("parameters")
    score=p.pct_change(lookback).where(eligible)
    w=pd.DataFrame(0.,index=p.index,columns=p.columns)
    for t,row in score.iterrows():
        picks=row[row>0].sort_values(ascending=False,kind="stable").head(top).index
        if len(picks): w.loc[t,picks]=gross/len(picks)
    return w

def run_portfolio(opens, closes, targets, capital=100000., cost_bps=5., max_drawdown=.05):
    """Close targets executed at next open; no borrowing; fractional shares."""
    o,c=validate_panel(opens),validate_panel(closes)
    if not o.index.equals(c.index) or not o.columns.equals(c.columns) or not o.index.equals(targets.index) or not o.columns.equals(targets.columns):
        raise ValueError("panels not aligned")
    w=targets.to_numpy(float)
    if not np.isfinite(w).all() or (w<0).any() or (w.sum(axis=1)>1+1e-10).any(): raise ValueError("invalid weights")
    if not np.isfinite([capital,cost_bps,max_drawdown]).all() or capital<=0 or not 0<=cost_bps<10000 or not 0<max_drawdown<=1: raise ValueError("config")
    q=np.zeros(o.shape[1]); cash=capital; peak=capital; halted=False; rows=[]; rate=cost_bps/10000
    for i,(a,b) in enumerate(zip(o.to_numpy(),c.to_numpy())):
        eq=cash+q@a; peak=max(peak,eq); halted=halted or eq<=peak*(1-max_drawdown)
        goal=np.zeros_like(q) if i==0 or halted else w[i-1]*eq/a
        sell=np.minimum(goal-q,0); sell_fee=float(-sell@a*rate)
        cash-=sell@a+sell_fee; q+=sell
        buy=np.maximum(goal-q,0); need=float(buy@a*(1+rate))
        if need>cash and need>0: buy*=max(cash,0)/need
        buy_fee=float(buy@a*rate); cash-=buy@a+buy_fee; q+=buy
        eq=float(cash+q@b); peak=max(peak,eq); halted=halted or eq<=peak*(1-max_drawdown)
        rows.append((eq,cash,float(q@b),sell_fee+buy_fee,float((buy-sell)@a),halted))
    return pd.DataFrame(rows,index=o.index,columns=["equity","cash","market_value","cost","turnover_notional","halted"])

def benchmark_equal_weight(opens, closes, eligible, capital=100000., cost_bps=5.):
    if not eligible.index.equals(closes.index) or not eligible.columns.equals(closes.columns): raise ValueError("mask")
    w=eligible.astype(float); w=w.div(w.sum(axis=1).replace(0,np.nan),axis=0).fillna(0.)
    return run_portfolio(opens,closes,w,capital,cost_bps,max_drawdown=1.)
