"""Univariate exponential Hawkes process: Ogata thinning and likelihood."""
import numpy as np

def simulate(mu=.8, alpha=.6, beta=1., horizon=100., seed=7):
    """Intensity mu + sum alpha exp(-beta(t-ti)); empty prehistory."""
    if not (mu>0 and 0<=alpha<beta and horizon>0): raise ValueError("stationary parameters required")
    rng=np.random.default_rng(seed); t=0.; excitation=0.; events=[]
    while t<horizon:
        upper=mu+excitation
        dt=rng.exponential(1/upper); t+=dt
        if t>=horizon: break
        excitation*=np.exp(-beta*dt)
        if rng.random()*upper<=mu+excitation:
            events.append(t); excitation+=alpha
    return np.array(events)

def log_likelihood(times, horizon, mu, alpha, beta):
    t=np.asarray(times,float)
    if not (mu>0 and 0<=alpha<beta and horizon>0) or t.ndim!=1 or not np.isfinite(t).all() or (t<0).any() or (t>=horizon).any() or (np.diff(t)<=0).any():
        raise ValueError("invalid events or parameters")
    prev=0.; g=0.; log_sum=0.
    for event in t:
        g*=np.exp(-beta*(event-prev)); log_sum+=np.log(mu+g)
        g+=alpha; prev=event
    integral=mu*horizon+alpha/beta*np.sum(-np.expm1(-beta*(horizon-t)))
    return float(log_sum-integral)

def demo():
    mu=.8; horizon=1000
    return [{"branching_ratio":a,"observed_rate":len(simulate(mu,a,1,horizon,seed=17))/horizon,"stationary_rate":mu/(1-a)} for a in (0.,.3,.6,.8)]
