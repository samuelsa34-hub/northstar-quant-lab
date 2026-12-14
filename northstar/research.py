"""V0.4: reproducible experiments, chronological validation and stress."""
from dataclasses import dataclass,asdict
import hashlib,json
import numpy as np
import pandas as pd
from .backtest import run,metrics,Config

def fingerprint(frame):
    h=hashlib.sha256()
    h.update(str(list(frame.columns)).encode())
    h.update(str(list(frame.dtypes)).encode())
    h.update(pd.util.hash_pandas_object(frame,index=True).values.tobytes())
    return h.hexdigest()

@dataclass(frozen=True)
class Experiment:
    hypothesis_id:str
    hypothesis:str
    data_hash:str
    code_commit:str
    parameters:dict
    holdout_start:str
    def digest(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True,allow_nan=False).encode()).hexdigest()

def purged_splits(n,train,test,embargo=0,label_horizon=0):
    """Expanding training, gap covers label horizon + embargo; no future training."""
    if min(train,test)<2 or min(embargo,label_horizon)<0: raise ValueError("split")
    gap=embargo+label_horizon
    for start in range(train+gap,n-test+1,test):
        yield np.arange(start-gap),np.arange(start,start+test)

def nested_search(frame, candidates, outer_train=252, outer_test=63, inner_train=126,inner_test=42,gap=0,cfg=Config()):
    """Select solely on inner validation; fresh cash each fold. Candidates must be causal."""
    if not candidates or gap<0: raise ValueError("candidates/gap")
    rows=[]
    for tr,te in purged_splits(len(frame),outer_train,outer_test,embargo=gap):
        train=frame.iloc[tr]; scores={}
        for name,fn in candidates.items():
            vals=[]
            for it,iv in purged_splits(len(train),inner_train,inner_test,embargo=gap):
                history=train.iloc[:iv[-1]+1]
                out=run(train.iloc[iv],fn(history).iloc[iv],cfg)
                v=metrics(out,cfg.capital)["sharpe"]
                if v is not None: vals.append(v)
            scores[name]=float(np.mean(vals)) if vals else -np.inf
        valid={k:v for k,v in scores.items() if np.isfinite(v)}
        if not valid: continue
        best=max(sorted(valid),key=valid.get)
        hist=frame.iloc[:te[-1]+1]; res=run(frame.iloc[te],candidates[best](hist).iloc[te],cfg)
        rows.append({"selected":best,"inner_sharpe":valid[best],"start":str(frame.index[te[0]]),"end":str(frame.index[te[-1]]),**metrics(res,cfg.capital)})
    return rows

def stress_costs(frame,signals,costs=(0,5,10,25),capital=100000.):
    return [{"cost_bps":b,**metrics(run(frame,signals,Config(capital=capital,cost_bps=b)),capital)} for b in costs]

def rolling_sharpe(returns,window=63):
    if window<2: raise ValueError("window")
    return np.sqrt(252)*returns.rolling(window).mean()/returns.rolling(window).std().replace(0,np.nan)

def shrink_covariance(returns,shrink=.2):
    if not 0<=shrink<=1 or len(returns)<2 or not np.isfinite(returns.to_numpy()).all(): raise ValueError("covariance inputs")
    c=returns.cov().to_numpy(); target=np.diag(np.diag(c))
    return (1-shrink)*c+shrink*target

def inverse_volatility(returns,gross=.8):
    if not 0<=gross<=1 or len(returns)<2 or not np.isfinite(returns.to_numpy()).all(): raise ValueError("weights")
    vol=returns.std(); inv=1/vol.where(vol>0); inv=inv.fillna(0.)
    return gross*inv/inv.sum() if inv.sum()>0 else inv
