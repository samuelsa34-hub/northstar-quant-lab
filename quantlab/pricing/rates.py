import numpy as np
from scipy.optimize import brentq

def bond(face,coupon,yield_rate,years,frequency=2):
    n=round(years*frequency)
    if face<=0 or n<1 or abs(n-years*frequency)>1e-8 or frequency<1 or 1+yield_rate/frequency<=0: raise ValueError('Require regular whole coupon periods and valid yield')
    t=np.arange(1,n+1); cash=np.full(n,face*coupon/frequency); cash[-1]+=face; d=1+yield_rate/frequency; pv=cash*d**(-t); price=pv.sum(); macaulay=(pv*t/frequency).sum()/price
    return {'price':price,'macaulay_duration':macaulay,'modified_duration':macaulay/d,'dv01':price*macaulay/d*1e-4,'convexity':(pv*t*(t+1)).sum()/price/(frequency*d)**2}
def ytm(price,face,coupon,years,frequency=2): return brentq(lambda y:bond(face,coupon,y,years,frequency)['price']-price,-.9*frequency,10.)
def forward(S,T,r,carry=0.): return S*np.exp((r-carry)*T)
def fx_forward(spot,T,domestic,foreign): return forward(spot,T,domestic,foreign)
def swap_rate(discounts,accruals):
    d=np.asarray(discounts,float); a=np.asarray(accruals,float)
    if d.shape!=a.shape or d.ndim!=1 or not len(d) or (d<=0).any() or (a<=0).any(): raise ValueError('Invalid curve')
    return (1-d[-1])/(a@d)
