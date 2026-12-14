"""European theoretical pricing and expiration payoff; not an options execution engine."""
from math import log,sqrt,exp,erf,pi,isfinite

def _n(x): return (1+erf(x/sqrt(2)))/2

def black_scholes(s,k,t,r,sigma,kind='call',q=0.):
    if not all(isfinite(x) for x in (s,k,t,r,sigma,q)) or min(s,k,t,sigma)<=0 or kind not in ('call','put'): raise ValueError('parameters')
    d1=(log(s/k)+(r-q+sigma*sigma/2)*t)/(sigma*sqrt(t)); d2=d1-sigma*sqrt(t)
    a=s*exp(-q*t); b=k*exp(-r*t); density=exp(-d1*d1/2)/sqrt(2*pi)
    call=kind=='call'
    return {'price':a*_n(d1)-b*_n(d2) if call else b*_n(-d2)-a*_n(-d1),'delta':exp(-q*t)*(_n(d1) if call else _n(d1)-1),'gamma':exp(-q*t)*density/(s*sigma*sqrt(t)),'vega_per_vol_point':a*density*sqrt(t)/100}

def vertical_payoff(spot,long_strike,short_strike,net_debit,kind='call',multiplier=100):
    if not all(isfinite(x) for x in (spot,long_strike,short_strike,net_debit,multiplier)) or min(spot,long_strike,short_strike)<0 or min(long_strike,short_strike,multiplier)<=0 or long_strike==short_strike or kind not in ('call','put'): raise ValueError('parameters')
    intrinsic=lambda k: max(spot-k,0) if kind=='call' else max(k-spot,0)
    return multiplier*(intrinsic(long_strike)-intrinsic(short_strike)-net_debit)
