"""Two-period martingale optimal transport on finite grids."""
import numpy as np
from scipy.optimize import linprog

def bounds(x, p, y, q, payoff, rate=0., maturity=1.):
    """Bounds with discounted/forward-normalized states, E[Y|X]=X.
    p and q are prescribed risk-neutral marginals. Payoff receives grids.
    No interpolation, calibration, or extrapolation of market quotes.
    """
    x,p,y,q = map(lambda z: np.asarray(z,dtype=float), (x,p,y,q))
    if any(z.ndim != 1 or not np.isfinite(z).all() for z in (x,p,y,q)):
        raise ValueError("finite one-dimensional inputs required")
    if len(x)!=len(p) or len(y)!=len(q) or not len(x) or not len(y):
        raise ValueError("marginal dimensions")
    if min(p.min(),q.min())<0 or min(x.min(),y.min())<0 or not np.isclose(p.sum(),1) or not np.isclose(q.sum(),1):
        raise ValueError("nonnegative states and normalized probabilities required")
    if not np.isclose(x@p,y@q) or maturity<0:
        raise ValueError("unequal means or invalid maturity")
    n,m=len(x),len(y)
    A=[]; b=[]
    for i in range(n):
        row=np.zeros((n,m)); row[i,:]=1; A.append(row.ravel()); b.append(p[i])
        row=np.zeros((n,m)); row[i,:]=y-x[i]; A.append(row.ravel()); b.append(0.)
    for j in range(m):
        row=np.zeros((n,m)); row[:,j]=1; A.append(row.ravel()); b.append(q[j])
    c=np.asarray(payoff(x[:,None],y[None,:]),float)
    c=np.broadcast_to(c,(n,m)).ravel()
    if not np.isfinite(c).all(): raise ValueError("nonfinite payoff")
    out={}
    for name,sign in (("lower",1),("upper",-1)):
        z=linprog(sign*c,A_eq=A,b_eq=b,bounds=(0,None),method="highs")
        if not z.success: raise ValueError("no feasible coupling: "+z.message)
        out[name]=float(sign*z.fun*np.exp(-rate*maturity))
        out[name+"_coupling"]=z.x.reshape(n,m)
    return out

def demo():
    x=[90,110]; p=[.5,.5]; y=[60,90,110,140]; q=[.25]*4
    return bounds(x,p,y,q,lambda a,b:np.maximum(b-a,0))
