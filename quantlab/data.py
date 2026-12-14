"""Strict wide-format adjusted-price panel and reproducible synthetic demo."""
import numpy as np
import pandas as pd

def validate(prices):
    p = prices.copy().astype(float)
    p.index = pd.to_datetime(p.index, errors='raise')
    if not p.index.is_monotonic_increasing or not p.index.is_unique or not p.columns.is_unique:
        raise ValueError('Dates must be strictly increasing and symbols unique.')
    if len(p)<3 or not len(p.columns) or not np.isfinite(p.to_numpy()).all() or (p<=0).any().any():
        raise ValueError('Use a complete, positive, finite price panel with at least three dates.')
    return p

def load_csv(path):
    return validate(pd.read_csv(path, index_col=0))

def demo(n=1250, seed=42):
    rng=np.random.default_rng(seed)
    symbols=['AAA','BBB','CCC','DDD','EEE','FFF','GGG','HHH','III','JJJ']
    market=rng.normal(.00025,.011,(n,1)); sector=rng.normal(0,.005,(n,2))
    noise=rng.normal(0,.012,(n,len(symbols)))
    returns=market+sector[:,np.arange(len(symbols))%2]+noise+np.linspace(-.00015,.00035,len(symbols))
    return validate(pd.DataFrame(100*np.exp(np.cumsum(returns,axis=0)),index=pd.bdate_range('2019-01-02',periods=n),columns=symbols))
