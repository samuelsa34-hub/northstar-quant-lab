from math import exp,log,sqrt,erf,isfinite
import numpy as np
from scipy.optimize import brentq

def norm(x): return .5*(1+erf(x/sqrt(2)))
def pdf(x): return exp(-x*x/2)/sqrt(2*np.pi)
def check(S,K,T,sigma,kind):
    if not all(isfinite(x) for x in (S,K,T,sigma)) or min(S,K)<=0 or min(T,sigma)<0 or kind not in ('call','put'): raise ValueError('Invalid option inputs')
def intrinsic(S,K,kind): return max(S-K,0) if kind=='call' else max(K-S,0)
def bsm(S,K,T,r,sigma,kind='call',q=0.):
    check(S,K,T,sigma,kind)
    if T==0: return intrinsic(S,K,kind)
    if sigma==0: return intrinsic(S*exp(-q*T),K*exp(-r*T),kind)
    d1=(log(S/K)+(r-q+sigma*sigma/2)*T)/(sigma*sqrt(T)); d2=d1-sigma*sqrt(T)
    if kind=='call': return S*exp(-q*T)*norm(d1)-K*exp(-r*T)*norm(d2)
    return K*exp(-r*T)*norm(-d2)-S*exp(-q*T)*norm(-d1)
def greeks(S,K,T,r,sigma,kind='call',q=0.):
    check(S,K,T,sigma,kind)
    if min(T,sigma)<=0: raise ValueError('Greeks require positive maturity and volatility')
    d1=(log(S/K)+(r-q+sigma*sigma/2)*T)/(sigma*sqrt(T)); d2=d1-sigma*sqrt(T); disc=exp(-q*T); kd=K*exp(-r*T)
    delta=disc*(norm(d1) if kind=='call' else norm(d1)-1); gamma=disc*pdf(d1)/(S*sigma*sqrt(T)); vega=S*disc*pdf(d1)*sqrt(T); theta=-S*disc*pdf(d1)*sigma/(2*sqrt(T))
    if kind=='call': theta+=-r*kd*norm(d2)+q*S*disc*norm(d1); rho=kd*T*norm(d2)
    else: theta+=r*kd*norm(-d2)-q*S*disc*norm(-d1); rho=-kd*T*norm(-d2)
    return {'delta':delta,'gamma':gamma,'vega_per_1pct':vega/100,'theta_per_calendar_day':theta/365,'rho_per_1pct':rho/100}
def implied_vol(price,S,K,T,r,kind='call',q=0.):
    if T<=0: raise ValueError('Positive maturity needed')
    floor=bsm(S,K,T,r,0,kind,q); cap=S*exp(-q*T) if kind=='call' else K*exp(-r*T)
    if not floor<=price<cap: raise ValueError('Outside no-arbitrage bounds')
    if price==floor: return 0.
    return brentq(lambda v:bsm(S,K,T,r,v,kind,q)-price,0,10,xtol=1e-10)
def binomial(S,K,T,r,sigma,kind='call',q=0.,steps=500,american=False):
    check(S,K,T,sigma,kind)
    if T==0: return intrinsic(S,K,kind)
    if steps<1 or sigma==0: raise ValueError('Positive vol and steps required')
    dt=T/steps; u=exp(sigma*sqrt(dt)); d=1/u; prob=(exp((r-q)*dt)-d)/(u-d)
    if not 0<=prob<=1: raise ValueError('Increase steps: invalid risk-neutral probability')
    j=np.arange(steps+1); spots=S*u**j*d**(steps-j); payoff=lambda x:np.maximum(x-K,0) if kind=='call' else np.maximum(K-x,0); val=payoff(spots)
    for i in range(steps-1,-1,-1):
        val=exp(-r*dt)*(prob*val[1:]+(1-prob)*val[:-1])
        if american: j=np.arange(i+1); val=np.maximum(val,payoff(S*u**j*d**(i-j)))
    return float(val[0])
def monte_carlo(S,K,T,r,sigma,kind='call',q=0.,paths=100000,seed=42):
    check(S,K,T,sigma,kind)
    if paths<2: raise ValueError('At least two paths')
    z=np.random.default_rng(seed).standard_normal(paths); st=S*np.exp((r-q-sigma*sigma/2)*T+sigma*sqrt(T)*z); v=exp(-r*T)*np.maximum(st-K if kind=='call' else K-st,0); se=v.std(ddof=1)/sqrt(paths)
    return {'price':float(v.mean()),'standard_error':float(se),'ci95_low':float(v.mean()-1.96*se),'ci95_high':float(v.mean()+1.96*se)}
