"""Avellaneda-Stoikov approximate quotes under stylized exponential fill intensity."""
import numpy as np

def quotes(mid, inventory, gamma, sigma, remaining, kappa):
    if not (mid>0 and gamma>0 and sigma>=0 and remaining>=0 and kappa>0): raise ValueError("invalid quote inputs")
    reservation=mid-inventory*gamma*sigma**2*remaining
    spread=gamma*sigma**2*remaining+2*np.log1p(gamma/kappa)/gamma
    return float(reservation-spread/2),float(reservation+spread/2)

def simulate(gamma=.1, sigma=2., kappa=1.5, intensity=8., horizon=1., steps=500, limit=10, seed=7):
    """Single-unit independent Bernoulli fills; no book priority, fees or real order API."""
    if not (intensity>=0 and steps>=1 and horizon>0 and limit>=1): raise ValueError("invalid simulation parameters")
    rng=np.random.default_rng(seed); dt=horizon/steps; mid=100.; q=0; cash=0.; inventory=[q]; pnl=[0.]
    for i in range(steps):
        bid,ask=quotes(mid,q,gamma,sigma,horizon-i*dt,kappa)
        # Clip crossed quotes to mid: stylized passive-only fills.
        bid=min(bid,mid); ask=max(ask,mid)
        if q<limit and rng.random()<-np.expm1(-intensity*np.exp(-kappa*(mid-bid))*dt):
            q+=1; cash-=bid
        if q>-limit and rng.random()<-np.expm1(-intensity*np.exp(-kappa*(ask-mid))*dt):
            q-=1; cash+=ask
        mid+=sigma*np.sqrt(dt)*rng.normal()
        if mid<=0: raise ValueError("arithmetic mid left positive domain")
        inventory.append(q); pnl.append(cash+q*mid)
    return {"inventory":np.array(inventory),"marked_pnl":np.array(pnl)}

def demo():
    return [{"inventory":q,"bid":quotes(100,q,.1,2,1,1.5)[0],"ask":quotes(100,q,.1,2,1,1.5)[1]} for q in (-5,0,5)]
