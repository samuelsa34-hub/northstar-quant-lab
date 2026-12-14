import numpy as np
from .common import normalize,select,hold_period

def sma(p, window=100):
    m=p.rolling(window).mean(); return normalize((p>m).astype(float).where(m.notna(),0))

def crossover(p, fast=20, slow=100):
    if not 0<fast<slow: raise ValueError('Require 0 < fast < slow')
    f=p.rolling(fast).mean(); s=p.rolling(slow).mean(); return normalize((f>s).astype(float).where(s.notna(),0))

def triple_ma(p, fast=10, middle=30, slow=100):
    if not 0<fast<middle<slow: raise ValueError('Require fast < middle < slow')
    f,m,s=(p.rolling(x).mean() for x in (fast,middle,slow)); return normalize(((f>m)&(m>s)).astype(float))

def breakout(p, window=55, exit_window=20):
    high=p.shift(1).rolling(window).max(); low=p.shift(1).rolling(exit_window).min()
    state=p.where(p>high, np.nan).notna().astype(float).where(p>high,np.nan)
    state=state.mask(p<low,0).ffill().fillna(0); return normalize(state)

def sector_rotation(p, lookback=126, period=21):
    return hold_period(select(p.pct_change(lookback).where(p>p.rolling(200).mean())),period)

def time_series(p, lookback=126):
    return normalize(np.sign(p.pct_change(lookback)))

def inverse_vol(p, window=63, period=21):
    return hold_period(normalize(1/p.pct_change().rolling(window).std()),period)

def dual_momentum(p, lookback=126, period=21):
    r=p.pct_change(lookback); return hold_period(select(r.where(r>0)),period)
