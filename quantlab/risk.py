import numpy as np
import pandas as pd

def metrics(frame, annual=252, rf=0.):
    eq=frame.equity; r=frame['return'].iloc[1:]; n=len(r); growth=eq.iloc[-1]/eq.iloc[0]; vol=r.std(ddof=1)*np.sqrt(annual); excess=r-rf/annual; downside=np.sqrt(np.mean(np.minimum(excess,0)**2))*np.sqrt(annual)
    dd=eq/eq.cummax()-1
    return {'Total return':growth-1,'CAGR':growth**(annual/n)-1 if n else np.nan,'Annual volatility':vol,'Sharpe':excess.mean()*annual/vol if vol>0 else np.nan,'Sortino':excess.mean()*annual/downside if downside>0 else np.nan,'Max drawdown':dd.min(),'Historical VaR 95%':max(0.,-r.quantile(.05)),'Historical ES 95%':max(0.,-r[r<=r.quantile(.05)].mean()),'Turnover sum':frame.turnover.sum(),'Trade costs':frame.trade_cost.sum(),'Borrow costs':frame.borrow_cost.sum()}

def covariance(p, window=126): return p.pct_change().tail(window).cov()*252

def portfolio_vol(weights,cov):
    w=np.asarray(weights); c=np.asarray(cov); return np.sqrt(max(0.,float(w@c@w)))

def stress(weights, shocks): return float(np.asarray(weights)@np.asarray(shocks))

def min_variance(cov):
    from scipy.optimize import minimize
    c=np.asarray(cov,float); n=len(c); res=minimize(lambda w:w@c@w,np.ones(n)/n,bounds=[(0,1)]*n,constraints={'type':'eq','fun':lambda w:w.sum()-1},method='SLSQP')
    if not res.success: raise RuntimeError(res.message)
    return res.x
