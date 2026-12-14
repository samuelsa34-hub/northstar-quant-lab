"""Discrete Almgren-Chriss-style temporary-impact/risk frontier."""
import numpy as np

def schedule(shares=10000., intervals=20, horizon=1., eta=1e-4, sigma=2., risk_aversion=1e-5):
    """Minimize eta/dt sum trades^2 + lambda*sigma^2*dt sum remaining^2.
    Excludes permanent impact (constant for fixed liquidation in simple linear model).
    """
    if not (shares>=0 and intervals>=2 and horizon>0 and eta>0 and sigma>=0 and risk_aversion>=0):
        raise ValueError("invalid execution parameters")
    dt=horizon/intervals; c=eta/dt; r=risk_aversion*sigma**2*dt
    n=intervals-1
    A=np.diag(np.full(n,2*c+r))
    if n>1: A+=np.diag(np.full(n-1,-c),1)+np.diag(np.full(n-1,-c),-1)
    b=np.zeros(n); b[0]=c*shares
    remaining=np.r_[shares,np.linalg.solve(A,b),0.]
    trades=-np.diff(remaining)
    return {"remaining":remaining,"trades":trades,"impact":float(c*(trades@trades)),
            "variance":float(sigma**2*dt*(remaining[1:]@remaining[1:]))}

def demo():
    return [{"lambda":l,**{k:v for k,v in schedule(risk_aversion=l).items() if k in ("impact","variance")}} for l in (0.,1e-5,1e-4,1e-3)]
