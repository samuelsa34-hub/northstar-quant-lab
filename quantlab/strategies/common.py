import numpy as np
import pandas as pd

def normalize(x):
    x=x.replace([np.inf,-np.inf],np.nan).fillna(0.)
    return x.div(x.abs().sum(axis=1).replace(0,np.nan),axis=0).fillna(0.)

def select(score, fraction=.2, long_short=False):
    """Strict ranks; choose disjoint tails, stable symbol order for ties."""
    out=pd.DataFrame(0.,index=score.index,columns=score.columns)
    for i,(_,row) in enumerate(score.iterrows()):
        valid=row.dropna().sort_values(ascending=False,kind='stable')
        if len(valid)<(2 if long_short else 1): continue
        n=max(1,int(len(valid)*fraction)); n=min(n,len(valid)//2) if long_short else n
        out.loc[out.index[i],valid.index[:n]]= (.5 if long_short else 1.)/n
        if long_short: out.loc[out.index[i],valid.index[-n:]]=-.5/n
    return out

def hold_period(weights, period=21):
    if period<1: raise ValueError('period must be positive')
    mask=np.arange(len(weights))%period==0
    return weights.where(pd.Series(mask,index=weights.index),axis=0).ffill().fillna(0.)
