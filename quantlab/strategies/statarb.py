import numpy as np
import pandas as pd
from .common import normalize

def reversal(p, lookback=5):
    r=p.pct_change(lookback); return normalize(-(r.sub(r.mean(axis=1),axis=0)))

def pairs(p, window=60, entry=2., exit=.5):
    """Fixed first pair; equal-dollar legs, rolling log-ratio (not cointegration proof)."""
    if p.shape[1]<2 or not 0<=exit<entry: raise ValueError('Need two assets and 0 <= exit < entry')
    x=np.log(p.iloc[:,0]/p.iloc[:,1]); z=(x-x.rolling(window).mean())/x.rolling(window).std(); state=0; positions=[]
    for v in z:
        if not np.isfinite(v): state=0
        elif state==0: state=-1 if v>entry else (1 if v< -entry else 0)
        elif state*v>=-exit: state=0
        positions.append(state)
    w=pd.DataFrame(0.,index=p.index,columns=p.columns); w.iloc[:,0]=np.array(positions)*.5; w.iloc[:,1]=-w.iloc[:,0]; return w

def cluster_reversal(p, groups=None, lookback=5):
    """Explicit symbol->group mapping; demo default alternating groups."""
    groups=groups or {c:str(i%2) for i,c in enumerate(p.columns)}
    if set(groups)!=set(p.columns): raise ValueError('All symbols need a group')
    r=p.pct_change(lookback); s=r.copy()
    for g in set(groups.values()):
        cols=[c for c in p.columns if groups[c]==g]; s[cols]=r[cols].sub(r[cols].mean(axis=1),axis=0)
    return normalize(-s)

def bollinger(p, window=20, entry=2., exit=.5):
    z=(p-p.rolling(window).mean())/p.rolling(window).std(); w=pd.DataFrame(0.,index=p.index,columns=p.columns)
    for c in p:
        state=0; states=[]
        for v in z[c]:
            if not np.isfinite(v): state=0
            elif state==0 and v< -entry: state=1
            elif state==1 and v>=-exit: state=0
            states.append(state)
        w[c]=states
    return normalize(w)

def weighted_regression(p, exposures, lookback=5, vol_window=63):
    """Cross-sectional WLS residual reversal; static exposures must be known ex ante."""
    X=exposures.reindex(p.columns).to_numpy(float); r=p.pct_change(lookback); var=p.pct_change().rolling(vol_window).var(); out=r*0
    for i in range(len(p)):
        y=r.iloc[i].to_numpy(); v=var.iloc[i].to_numpy(); good=np.isfinite(y)&np.isfinite(v)&(v>0)&np.isfinite(X).all(axis=1)
        if good.sum()<=X.shape[1]: continue
        x=X[good]; weights=1/v[good]; beta=np.linalg.lstsq(x*np.sqrt(weights[:,None]),y[good]*np.sqrt(weights),rcond=None)[0]
        row=np.zeros(len(y)); row[good]=-weights*(y[good]-x@beta); out.iloc[i]=row
    return normalize(out)
