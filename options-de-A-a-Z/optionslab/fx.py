"""
fx.py — Conventions du marché des options de change.
====================================================

En FX on ne cote pas des strikes mais des DELTAS, et pas des prix mais des VOLS :
- ATM : en général "delta-neutral straddle" (ATM DNS) : strike où call et put
  ont des deltas opposés ;
- 25Δ risk reversal : RR = vol(call 25Δ) - vol(put 25Δ)   -> pente du smile ;
- 25Δ butterfly     : BF = (vol(call 25Δ) + vol(put 25Δ))/2 - vol ATM -> courbure.
Il faut donc savoir passer delta -> strike, avec la bonne convention de delta :
spot ou forward, avec ou sans ajustement de prime (premium-adjusted).

Paire cotée FOR/DOM (ex. EURUSD : EUR étranger, USD domestique), S en DOM par FOR.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

from .black_scholes import bs_price

__all__ = ["fx_delta", "strike_from_delta", "atm_dns_strike", "smile_from_quotes", "vanna_volga_price"]


def _d1(S, K, T, rd, rf, s):
    return (np.log(S / K) + (rd - rf + 0.5 * s * s) * T) / (s * np.sqrt(T))


def fx_delta(S, K, T, rd, rf, s, option="call", convention="spot", premium_adjusted=False):
    """Delta FX selon la convention.

    spot      : e^{-rf T} N(d1)           (couverture avec du spot)
    forward   : N(d1)                     (couverture avec un forward)
    premium-adjusted : on retranche la prime payée en devise étrangère :
        delta_pa = delta - prime/S  ->  spot PA : e^{-rd T} (K/F) N(d2)
    Utilisé quand la prime est payée en devise étrangère (ex. USDJPY, prime en USD).
    """
    w = 1 if option == "call" else -1
    d1 = _d1(S, K, T, rd, rf, s)
    d2 = d1 - s * np.sqrt(T)
    F = S * np.exp((rd - rf) * T)
    if not premium_adjusted:
        base = w * norm.cdf(w * d1)
        return base * (np.exp(-rf * T) if convention == "spot" else 1.0)
    base = w * (K / F) * norm.cdf(w * d2)
    return base * (np.exp(-rf * T) if convention == "spot" else 1.0)


def strike_from_delta(delta, S, T, rd, rf, s, option="call", convention="spot", premium_adjusted=False):
    """Inverse le delta pour trouver le strike (résolution numérique robuste)."""
    F = S * np.exp((rd - rf) * T)
    f = lambda K: fx_delta(S, K, T, rd, rf, s, option, convention, premium_adjusted) - delta
    lo, hi = F * np.exp(-8 * s * np.sqrt(T)), F * np.exp(8 * s * np.sqrt(T))
    return brentq(f, lo, hi)


def atm_dns_strike(S, T, rd, rf, s, premium_adjusted=False):
    """Strike ATM "delta-neutral straddle".
    Sans ajustement : K = F e^{+s^2 T/2} ; avec ajustement de prime : K = F e^{-s^2 T/2}."""
    F = S * np.exp((rd - rf) * T)
    return F * np.exp((-0.5 if premium_adjusted else 0.5) * s * s * T)


def smile_from_quotes(atm, rr25, bf25):
    """Vols des pivots 25Δ à partir des cotations (convention "smile strangle" simple) :
        vol_call25 = ATM + BF + RR/2 ;  vol_put25 = ATM + BF - RR/2
    (le "market strangle" exact demande une calibration supplémentaire, cf. Clark 2011)."""
    return {"put25": atm + bf25 - rr25 / 2, "atm": atm, "call25": atm + bf25 + rr25 / 2}


def vanna_volga_price(S, K, T, rd, rf, pivots, vols):
    """Méthode vanna-volga (Castagna & Mercurio 2007).

    Idée : prix = BS(vol ATM) + coût de couverture du vega, de la vanna et de la volga
    avec trois options liquides (put 25Δ, ATM, call 25Δ). On trouve les poids x_i qui
    répliquent vega, vanna et volga de l'option cible, et on ajoute
    somme x_i [prix_marché(K_i) - BS(K_i, vol ATM)].
    pivots : [K1, K2, K3] ; vols : [s1, s2, s3] (s2 = ATM).
    Renvoie (prix, vol implicite équivalente approchée).
    """
    K1, K2, K3 = pivots
    s1, s2, s3 = vols

    def vega(Kx, s):
        d1 = _d1(S, Kx, T, rd, rf, s)
        return S * np.exp(-rf * T) * norm.pdf(d1) * np.sqrt(T)

    v = vega(K, s2)
    x1 = v / vega(K1, s2) * (np.log(K2 / K) * np.log(K3 / K)) / (np.log(K2 / K1) * np.log(K3 / K1))
    x2 = v / vega(K2, s2) * (np.log(K / K1) * np.log(K3 / K)) / (np.log(K2 / K1) * np.log(K3 / K2))
    x3 = v / vega(K3, s2) * (np.log(K / K1) * np.log(K / K2)) / (np.log(K3 / K1) * np.log(K3 / K2))
    bs = lambda Kx, s: bs_price(S, Kx, T, rd, s, rf, "call")
    price = bs(K, s2) + sum(x * (bs(Ki, si) - bs(Ki, s2)) for x, Ki, si in zip((x1, x2, x3), (K1, K2, K3), (s1, s2, s3)))
    iv = brentq(lambda s: bs(K, s) - price, 1e-4, 3.0)
    return float(price), float(iv)
