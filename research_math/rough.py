"""Fractional Brownian motion and roughness diagnostics, not a calibrated rBergomi pricer."""
import numpy as np

def fbm(h=.1, steps=256, paths=32, seed=7):
    """Exact finite-grid Gaussian covariance simulation on [0,1]. O(steps^3)."""
    if not 0<h<1 or not 2<=steps<=2048 or paths<1: raise ValueError("invalid grid/H")
    t=np.arange(1,steps+1)/steps
    cov=.5*(t[:,None]**(2*h)+t[None,:]**(2*h)-abs(t[:,None]-t[None,:])**(2*h))
    L=np.linalg.cholesky(cov)
    z=np.random.default_rng(seed).standard_normal((paths,steps))@L.T
    return np.column_stack((np.zeros(paths),z))

def estimate_h(log_vol, lags=(1,2,4,8,16,32)):
    """Slope/2 of log second moments of increments vs log lag; no CI."""
    z=np.atleast_2d(np.asarray(log_vol,float))
    lags=np.asarray(lags,int)
    if z.ndim!=2 or not np.isfinite(z).all() or len(lags)<2 or len(set(lags))<2 or min(lags)<1 or max(lags)>=z.shape[1]:
        raise ValueError("invalid observations/lags")
    v=np.array([np.mean((z[:,k:]-z[:,:-k])**2) for k in lags])
    if (v<=0).any(): raise ValueError("degenerate increments")
    return float(np.polyfit(np.log(lags),np.log(v),1)[0]/2)

def demo():
    return [{"H_true":h,"H_estimated":estimate_h(fbm(h,256,256,seed=21))} for h in (.1,.3,.5,.7)]
