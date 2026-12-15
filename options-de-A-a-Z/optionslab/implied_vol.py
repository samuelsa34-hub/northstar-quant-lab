"""
implied_vol.py — Retrouver la volatilité implicite à partir d'un prix de marché.
================================================================================

Sur un desk, on ne cote presque jamais une option en EUR : on la cote en VOL.
La vol implicite sigma_imp est l'unique sigma tel que

        BS(S, K, T, r, sigma_imp, q) = prix de marché.

Pourquoi est-elle unique ? Parce que vega > 0 : le prix BS est strictement
croissant en sigma. Il suffit donc d'inverser une fonction monotone.

Deux méthodes :
1. Newton-Raphson : sigma_{n+1} = sigma_n - (BS(sigma_n) - P) / vega(sigma_n)
   -> convergence quadratique, mais peut diverger loin de la monnaie (vega ~ 0).
2. Brent (bisection robuste) sur [1e-6, 5] -> toujours converge si le prix
   respecte les bornes d'arbitrage.
On essaie Newton puis on bascule sur Brent si besoin.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from .black_scholes import bs_price
from .greeks import vega

__all__ = ["implied_vol", "brenner_subrahmanyam", "price_bounds"]


def price_bounds(S, K, T, r, q=0.0, option="call"):
    """Bornes de non-arbitrage d'une option européenne.

    Call : max(S e^{-qT} - K e^{-rT}, 0) <= C <= S e^{-qT}
    Put  : max(K e^{-rT} - S e^{-qT}, 0) <= P <= K e^{-rT}
    Un prix hors de ces bornes n'a pas de vol implicite (et signale un arbitrage).
    """
    Fd, Kd = S * np.exp(-q * T), K * np.exp(-r * T)
    if option == "call":
        return max(Fd - Kd, 0.0), Fd
    return max(Kd - Fd, 0.0), Kd


def brenner_subrahmanyam(price, S, T):
    """Approximation ATM : C ~ 0.4 * S * sigma * sqrt(T)  =>  sigma ~ C / (0.4 S sqrt T).

    D'où vient 0.4 ? 1/sqrt(2 pi) = 0.3989. Formule de tête indispensable en
    entretien : un call ATM 1 an, vol 20 %, S = 100 vaut environ 8.
    """
    return price / (0.4 * S * np.sqrt(T))


def implied_vol(price, S, K, T, r, q=0.0, option="call", tol=1e-10, max_iter=100):
    """Vol implicite d'un prix d'option européenne (Newton puis Brent)."""
    lo, hi = price_bounds(S, K, T, r, q, option)
    if not (lo - 1e-12 <= price <= hi + 1e-12):
        raise ValueError(f"Prix {price:.6f} hors bornes d'arbitrage [{lo:.6f}, {hi:.6f}]")
    if price - lo < 1e-14:
        return 0.0
    # Point de départ : Brenner-Subrahmanyam borné
    sigma = float(np.clip(brenner_subrahmanyam(price, S, T), 0.05, 2.0))
    for _ in range(max_iter):
        diff = bs_price(S, K, T, r, sigma, q, option) - price
        if abs(diff) < tol:
            return sigma
        v = vega(S, K, T, r, sigma, q, scaled=False)
        if v < 1e-10:
            break
        new = sigma - diff / v
        if not (1e-6 < new < 5.0):
            break
        sigma = new
    f = lambda s: bs_price(S, K, T, r, s, q, option) - price
    return brentq(f, 1e-6, 5.0, xtol=tol)
