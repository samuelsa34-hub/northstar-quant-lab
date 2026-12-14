"""Simple reduced-form constant-hazard credit model; not ISDA standard."""
import numpy as np
from math import exp, isfinite
from scipy.optimize import brentq


def cds_legs(notional,T,r,hazard,recovery=.4,frequency=4):
    """Discrete premium/protection legs with default approximated at period end.
    No accrued premium on default; flat risk-free rate and hazard.
    Returns PV of protection and premium per unit spread.
    """
    if not all(map(isfinite,(notional,T,r,hazard,recovery))) or min(notional,T)<=0 or hazard<0 or not 0<=recovery<1 or frequency<1 or abs(T*frequency-round(T*frequency))>1e-8: raise ValueError('Invalid CDS inputs')
    t=np.arange(1,round(T*frequency)+1)/frequency; survival=np.exp(-hazard*t); discount=np.exp(-r*t); default=np.r_[1.,survival[:-1]]-survival
    return {'protection':float(notional*(1-recovery)*(discount@default)),'risky_annuity':float(notional*(discount@survival)/frequency),'survival':float(survival[-1])}


def cds_spread(T,r,hazard,recovery=.4,frequency=4):
    a=cds_legs(1.,T,r,hazard,recovery,frequency); return a['protection']/a['risky_annuity']


def hazard_from_spread(spread,T,r,recovery=.4,frequency=4):
    if spread<0 or not isfinite(spread): raise ValueError('Invalid spread')
    if spread==0: return 0.
    return brentq(lambda h:cds_spread(T,r,h,recovery,frequency)-spread,0,10)
