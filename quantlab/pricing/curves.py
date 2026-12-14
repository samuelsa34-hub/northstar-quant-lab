"""Single-curve educational par-swap bootstrap, equal accrual periods."""
import numpy as np
from .rates import swap_rate


def bootstrap_par(par_rates, accrual=1.):
    """Input par rates for consecutive maturities 1Δ,2Δ,...; output discount factors.
    Assumes no payment lag, one projection/discount curve, par at inception.
    """
    rates=np.asarray(par_rates,float)
    if rates.ndim!=1 or not rates.size or not np.isfinite(rates).all() or not np.isfinite(accrual) or accrual<=0: raise ValueError('Invalid par curve')
    discounts=[]
    for c in rates:
        denom=1+c*accrual
        if denom<=0: raise ValueError('Invalid par quote')
        d=(1-c*accrual*sum(discounts))/denom
        if d<=0: raise ValueError('Curve implies non-positive discount factor')
        discounts.append(d)
    return np.asarray(discounts)


def zero_rates(discounts,accrual=1.):
    d=np.asarray(discounts,float)
    if d.ndim!=1 or not d.size or not np.isfinite(d).all() or (d<=0).any() or accrual<=0: raise ValueError('Invalid discounts')
    return -np.log(d)/(accrual*np.arange(1,len(d)+1))


def forward_rates(discounts,accrual=1.):
    d=np.asarray(discounts,float); zero_rates(d,accrual)
    return (np.r_[1.,d[:-1]]/d-1)/accrual


def payer_swap_pv(notional,fixed_rate,discounts,accrual=1.):
    """Receive floating, pay fixed; valuation at reset, no accrued amount."""
    d=np.asarray(discounts,float); zero_rates(d,accrual)
    if not np.isfinite([notional,fixed_rate]).all() or notional<=0: raise ValueError('Invalid swap inputs')
    return float(notional*(1-d[-1]-fixed_rate*accrual*d.sum()))


def swap_dv01(notional,fixed_rate,par_rates,accrual=1.):
    """Signed payer swap PV change under +1 bp parallel par-quote shock."""
    rates=np.asarray(par_rates,float)
    return payer_swap_pv(notional,fixed_rate,bootstrap_par(rates+.0001,accrual),accrual)-payer_swap_pv(notional,fixed_rate,bootstrap_par(rates,accrual),accrual)


def black_swaption(notional,forward_swap,strike,expiry,r,vol,annuity,kind='call'):
    """Lognormal swaption approximation. annuity is already discounted to today.
    r is reserved for interface compatibility; no extra discount is applied.
    """
    from .advanced import black76
    if not np.isfinite([notional,annuity,r]).all() or min(notional,annuity)<=0: raise ValueError('Invalid notional or annuity')
    return notional*annuity*black76(forward_swap,strike,expiry,0.,vol,kind)
