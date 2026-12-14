import numpy as np
from .backtest import run,metrics,Config

def walk_forward(frame, strategy, train=252, test=63, cfg=Config()):
    """Fixed parameters; chronological test folds; independent reset of capital and risk."""
    if min(train,test)<2 or len(frame)<train+test: raise ValueError('insufficient data')
    out=[]
    for start in range(train,len(frame)-test+1,test):
        history=frame.iloc[:start+test]
        sig=strategy(history).iloc[start:start+test]
        block=frame.iloc[start:start+test]
        # No position carried across independent folds; first fill at second session.
        result=run(block,sig,cfg)
        out.append({'start':str(block.index[0].date()),'end':str(block.index[-1].date()),**metrics(result,cfg.capital)})
    return out

def block_bootstrap(returns, simulations=1000, block=10, seed=42):
    r=np.asarray(returns,float)
    if len(r)<block or block<1 or simulations<1 or not np.isfinite(r).all() or (r<=-1).any(): raise ValueError('invalid returns')
    rng=np.random.default_rng(seed); end=[]; dd=[]
    for _ in range(simulations):
        starts=rng.integers(0,len(r)-block+1,int(np.ceil(len(r)/block)))
        x=np.concatenate([r[i:i+block] for i in starts])[:len(r)]
        p=np.r_[1.,np.cumprod(1+x)]; end.append(p[-1]-1); dd.append(np.max(1-p/np.maximum.accumulate(p)))
    return {'return_p05':float(np.quantile(end,.05)),'drawdown_p95':float(np.quantile(dd,.95))}
