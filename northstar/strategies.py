import pandas as pd

def trend(d, fast=20, slow=100):
    if not 0 < fast < slow: raise ValueError('windows')
    c=d.close
    return (c.rolling(fast).mean()>c.rolling(slow).mean()).astype(float)

def momentum(d, lookback=60):
    if lookback<1: raise ValueError('lookback')
    return (d.close.pct_change(lookback)>0).astype(float)

def reversion(d, window=20, entry=1.5, exit=.2):
    if window<2 or not 0<=exit<entry: raise ValueError('parameters')
    c=d.close; z=(c-c.rolling(window).mean())/c.rolling(window).std().replace(0,float('nan'))
    state=0; out=[]
    for value in z:
        if pd.notna(value):
            if value < -entry: state=1
            elif value > -exit: state=0
        out.append(state)
    return pd.Series(out,index=d.index,dtype=float)

def breakout(d, entry=55, exit=20):
    if not 0<exit<entry: raise ValueError('windows')
    hi=d.high.shift(1).rolling(entry).max(); lo=d.low.shift(1).rolling(exit).min()
    state=0; out=[]
    for c,h,l in zip(d.close,hi,lo):
        if c>h: state=1
        elif c<l: state=0
        out.append(state)
    return pd.Series(out,index=d.index,dtype=float)

REGISTRY={'trend':trend,'momentum':momentum,'reversion':reversion,'breakout':breakout}
