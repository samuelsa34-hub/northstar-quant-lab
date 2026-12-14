"""Level-2 piecewise-linear path signature and lead-lag quadratic variation."""
import numpy as np

def signature2(path):
    x=np.asarray(path,float)
    if x.ndim!=2 or len(x)<2 or not np.isfinite(x).all(): raise ValueError("finite path matrix required")
    s=np.zeros(x.shape[1]); A=np.zeros((len(s),len(s)))
    for d in np.diff(x,axis=0):
        A+=np.outer(s,d)+.5*np.outer(d,d)
        s+=d
    return s,A

def lead_lag(values):
    z=np.asarray(values,float)
    if z.ndim!=1 or len(z)<2 or not np.isfinite(z).all(): raise ValueError("finite series required")
    out=[(z[0],z[0])]
    for a,b in zip(z[:-1],z[1:]): out.extend(((b,a),(b,b)))
    return np.array(out)

def quadratic_variation(values):
    _,A=signature2(lead_lag(values))
    return float(A[0,1]-A[1,0])

def demo():
    a=np.array([0.,1.,0.]); b=np.array([0.,2.,0.])
    return {"same_endpoint":True,"QV_A":quadratic_variation(a),"QV_B":quadratic_variation(b)}
