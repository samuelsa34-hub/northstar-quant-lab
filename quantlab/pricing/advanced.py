"""Original educational implementations of standard derivatives models.
All rates continuously compounded unless noted; prices per unit, no fees.
"""
from math import exp, log, sqrt, isfinite
import numpy as np
from .options import norm, pdf, bsm, implied_vol


def _sign(kind):
    if kind not in ('call','put'): raise ValueError('kind must be call or put')
    return 1 if kind=='call' else -1


def black76(F,K,T,r,sigma,kind='call'):
    """European option on a forward/futures with lognormal terminal forward."""
    s=_sign(kind)
    if not all(map(isfinite,(F,K,T,r,sigma))) or min(F,K)<=0 or min(T,sigma)<0: raise ValueError('Invalid Black-76 inputs')
    if T*sigma==0: return exp(-r*T)*max(s*(F-K),0)
    d1=(log(F/K)+.5*sigma**2*T)/(sigma*sqrt(T)); d2=d1-sigma*sqrt(T)
    return exp(-r*T)*s*(F*norm(s*d1)-K*norm(s*d2))


def bachelier(F,K,T,r,sigma_normal,kind='call'):
    """Normal model: sigma is absolute price units per sqrt(year)."""
    s=_sign(kind)
    if not all(map(isfinite,(F,K,T,r,sigma_normal))) or min(T,sigma_normal)<0: raise ValueError('Invalid normal model inputs')
    a=sigma_normal*sqrt(T)
    if a==0: return exp(-r*T)*max(s*(F-K),0)
    d=(F-K)/a
    return exp(-r*T)*(s*(F-K)*norm(s*d)+a*pdf(d))


def cash_digital(S,K,T,r,sigma,kind='call',q=0.,cash=1.):
    """Cash-or-nothing binary, strict ITM payoff at maturity."""
    s=_sign(kind)
    if not all(map(isfinite,(S,K,T,r,sigma,q,cash))) or min(S,K)<=0 or min(T,sigma,cash)<0: raise ValueError('Invalid binary inputs')
    if T*sigma==0: return cash*exp(-r*T)*float(s*(S*exp((r-q)*T)-K)>0)
    d2=(log(S/K)+(r-q-.5*sigma**2)*T)/(sigma*sqrt(T))
    return cash*exp(-r*T)*norm(s*d2)


def exotic_mc(S,K,T,r,sigma,kind='call',q=0.,product='asian',barrier=None,steps=64,paths=20000,seed=42):
    """Discrete-monitoring arithmetic Asian, up-and-out, down-and-out or floating lookback.
    No rebate. Average includes fixing at each of steps future dates, excludes spot.
    Barrier monitoring includes inception; continuous monitoring not approximated by bridge.
    """
    s=_sign(kind)
    if not all(map(isfinite,(S,K,T,r,sigma,q))) or min(S,K,T)<=0 or sigma<0 or not 1<=steps<=10000 or not 2<=paths<=1000000: raise ValueError('Invalid MC inputs')
    if product not in ('asian','up-and-out','down-and-out','lookback'): raise ValueError('Unknown exotic')
    if 'out' in product and (barrier is None or not isfinite(barrier) or barrier<=0): raise ValueError('Positive barrier required')
    rng=np.random.default_rng(seed); dt=T/steps
    st=np.full(paths,S,dtype=float); avg=np.zeros(paths); lo=st.copy(); hi=st.copy()
    for _ in range(steps):
        st*=np.exp((r-q-.5*sigma**2)*dt+sigma*sqrt(dt)*rng.standard_normal(paths)); avg+=st/steps; lo=np.minimum(lo,st); hi=np.maximum(hi,st)
    if product=='asian': payoff=np.maximum(s*(avg-K),0)
    elif product=='lookback': payoff=st-lo if s==1 else hi-st
    else: payoff=np.maximum(s*(st-K),0)*((hi<barrier) if product=='up-and-out' else (lo>barrier))
    value=exp(-r*T)*payoff; se=value.std(ddof=1)/sqrt(paths)
    return {'price':float(value.mean()),'standard_error':float(se),'ci95_low':float(value.mean()-1.96*se),'ci95_high':float(value.mean()+1.96*se)}


def iv_surface(spot,strikes,maturities,prices,r,q=0.,kind='call'):
    """Independent implied-vol inversion; not arbitrage-free interpolation.
    Input matrix shape (maturities, strikes); invalid quotes return NaN.
    """
    strikes=np.asarray(strikes,float); maturities=np.asarray(maturities,float); prices=np.asarray(prices,float)
    if strikes.ndim!=1 or maturities.ndim!=1 or prices.shape!=(len(maturities),len(strikes)): raise ValueError('Quote matrix shape mismatch')
    if spot<=0 or (strikes<=0).any() or (maturities<=0).any() or not np.isfinite(strikes).all() or not np.isfinite(maturities).all(): raise ValueError('Positive finite strikes and maturities required')
    _sign(kind); out=np.full(prices.shape,np.nan)
    for i,t in enumerate(maturities):
        for j,k in enumerate(strikes):
            try: out[i,j]=implied_vol(prices[i,j],spot,k,t,r,kind,q)
            except (ValueError,RuntimeError): pass
    return out


def option_stress(S,K,T,r,sigma,kind='call',q=0.,spot_shocks=(-.2,-.1,0,.1,.2),vol_shocks=(-.1,0,.1)):
    """Full repricing spot/absolute volatility shocks; no elapsed time."""
    base=bsm(S,K,T,r,sigma,kind,q)
    return np.array([[bsm(S*(1+x),K,T,r,max(0,sigma+y),kind,q)-base for x in spot_shocks] for y in vol_shocks])
