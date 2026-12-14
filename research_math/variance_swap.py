"""Continuous-path log-contract variance replication using a finite strike strip."""
import numpy as np
from scipy.integrate import trapezoid
from scipy.special import ndtr

def black_forward(F,K,T,vol,rate=0.,put=False):
    K=np.asarray(K,float)
    if not (F>0 and T>0 and vol>0) or (K<=0).any(): raise ValueError("positive forward/strikes/maturity/vol required")
    d1=(np.log(F/K)+.5*vol**2*T)/(vol*np.sqrt(T)); d2=d1-vol*np.sqrt(T)
    if put: return np.exp(-rate*T)*(K*ndtr(-d2)-F*ndtr(-d1))
    return np.exp(-rate*T)*(F*ndtr(d1)-K*ndtr(d2))

def fair_variance(F,T,rate,put_strikes,puts,call_strikes,calls):
    kp,p,kc,c=map(lambda a:np.asarray(a,float),(put_strikes,puts,call_strikes,calls))
    if not (F>0 and T>0) or any(a.ndim!=1 or len(a)<2 or not np.isfinite(a).all() for a in (kp,p,kc,c)):
        raise ValueError("invalid strip")
    if len(kp)!=len(p) or len(kc)!=len(c) or min(kp)<=0 or (np.diff(kp)<=0).any() or (np.diff(kc)<=0).any() or not np.isclose(kp[-1],F) or not np.isclose(kc[0],F) or min(p)<0 or min(c)<0:
        raise ValueError("ordered OTM strip must meet at forward")
    return float(2*np.exp(rate*T)/T*(trapezoid(p/kp**2,kp)+trapezoid(c/kc**2,kc)))

def demo():
    F=100; T=1; v=.25; r=.03; results=[]
    for lower,upper in ((.8,1.2),(.5,2.),(.05,5.)):
        kp=np.geomspace(F*lower,F,1001); kc=np.geomspace(F,F*upper,1001)
        est=fair_variance(F,T,r,kp,black_forward(F,kp,T,v,r,True),kc,black_forward(F,kc,T,v,r))
        results.append({"strike_range":[lower,upper],"implied_variance":est,"target_variance":v*v})
    return results
