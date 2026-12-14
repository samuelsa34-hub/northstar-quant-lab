import numpy as np
import pandas as pd
from .common import normalize

def knn(p, train=252, horizon=5, k=15, stride=5):
    """Rolling KNN regression. Training labels end no later than signal date."""
    if min(train,horizon,k,stride)<1 or k>train: raise ValueError('Invalid KNN parameters')
    out=pd.DataFrame(0.,index=p.index,columns=p.columns)
    for c in p:
        s=p[c]; features=np.column_stack([s.pct_change(5),s.pct_change(20),s.pct_change().rolling(20).std()]); labels=(s.shift(-horizon)/s-1).to_numpy(); pred=np.zeros(len(s))
        for i in range(train+horizon+20,len(s),stride):
            end=i-horizon+1; start=end-train; X=features[start:end]; y=labels[start:end]; ok=np.isfinite(X).all(axis=1)&np.isfinite(y); X=X[ok]; y=y[ok]
            if len(y)<k or not np.isfinite(features[i]).all(): continue
            scale=X.std(axis=0); scale[scale==0]=1; d=np.sum(((X-features[i])/scale)**2,axis=1); pred[i:i+stride]=float(y[np.argsort(d,kind='stable')[:k]].mean()>0)
        out[c]=pred
    return normalize(out)
