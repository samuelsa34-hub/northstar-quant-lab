import numpy as np
from .common import normalize,select,hold_period

def momentum(p, lookback=252, skip=21, period=21, long_short=False):
    return hold_period(select(p.shift(skip)/p.shift(lookback+skip)-1,long_short=long_short),period)

def low_vol(p, lookback=126, period=21):
    return hold_period(select(-p.pct_change().rolling(lookback).std()),period)

def residual_momentum(p, lookback=126, period=21):
    r=p.pct_change(); m=r.mean(axis=1); beta=r.rolling(lookback).cov(m).div(m.rolling(lookback).var(),axis=0)
    residual=r-beta.mul(m,axis=0)
    return hold_period(select(residual.rolling(lookback).mean()/residual.rolling(lookback).std(),long_short=True),period)

def multifactor(p, lookback=126, period=21):
    mom=p.pct_change(lookback); vol=p.pct_change().rolling(lookback).std()
    return hold_period(select(mom.rank(axis=1,pct=True)+(-vol).rank(axis=1,pct=True)),period)

def value(p, fundamentals, period=21):
    """fundamentals = point-in-time book value per share, already aligned and release-lagged."""
    return hold_period(select(fundamentals.reindex_like(p)/p),period)

def earnings_momentum(p, sue, period=21):
    """sue = point-in-time standardized unexpected earnings panel."""
    return hold_period(select(sue.reindex_like(p),long_short=True),period)

def implied_vol_signal(p, call_iv, put_iv, period=21):
    score=call_iv.reindex_like(p).diff(21)-put_iv.reindex_like(p).diff(21)
    return hold_period(select(score,long_short=True),period)
