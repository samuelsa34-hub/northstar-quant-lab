from .common import select,hold_period,normalize
import numpy as np

def carry(p, carry_scores, period=21):
    """Supplied observable annualized carry; not inferred from spot returns."""
    return hold_period(select(carry_scores.reindex_like(p),long_short=True),period)

def carry_momentum(p, carry_scores, lookback=126, period=21):
    score=carry_scores.reindex_like(p).rank(axis=1,pct=True)+p.pct_change(lookback).rank(axis=1,pct=True)
    return hold_period(select(score,long_short=True),period)

def vol_target(p, target=.10, window=63):
    """Long-only equal-weight basket with realized-volatility exposure cap of 100%."""
    if not 0<target<=1: raise ValueError('Invalid target volatility')
    basket=p.pct_change().mean(axis=1); vol=basket.rolling(window).std()*np.sqrt(252); exposure=(target/vol).clip(upper=1).fillna(0)
    return p.notna().astype(float).div(p.shape[1]).mul(exposure,axis=0)
