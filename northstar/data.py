import numpy as np
import pandas as pd

def validate(frame):
    """One symbol, session-indexed, consistently adjusted OHLC; no imputations."""
    df = frame.copy()
    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError('DatetimeIndex required')
    if not df.index.is_monotonic_increasing or not df.index.is_unique or df.empty:
        raise ValueError('Unique chronological sessions required')
    cols = ['open','high','low','close','volume']
    df = df[cols].astype(float)
    if not np.isfinite(df.to_numpy()).all() or (df[cols[:4]] <= 0).any().any() or (df.volume < 0).any():
        raise ValueError('Invalid data')
    if ((df.high < df[['open','close','low']].max(axis=1)) | (df.low > df[['open','close','high']].min(axis=1))).any():
        raise ValueError('Inconsistent OHLC')
    return df

def load_csv(path):
    return validate(pd.read_csv(path, parse_dates=['date']).set_index('date'))

def synthetic(n=850, seed=42):
    rng=np.random.default_rng(seed)
    idx=pd.bdate_range('2020-01-02',periods=n)
    close=100*np.exp(np.cumsum(rng.normal(.0002,.014,n)))
    op=np.r_[100,close[:-1]]*np.exp(rng.normal(0,.003,n))
    return validate(pd.DataFrame({'open':op,'high':np.maximum(op,close)*1.004,'low':np.minimum(op,close)*.996,'close':close,'volume':rng.integers(100000,1000000,n)},index=idx))
