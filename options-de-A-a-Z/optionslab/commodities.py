"""
commodities.py — Options sur matières premières : spreads, effet Samuelson, asiatiques (APO).
==============================================================================================

Spécificités des commodities :
- on traite des FUTURES (pas de spot stockable facilement) -> modèle de Black ;
- la courbe des futures peut être en contango (futures > spot : coût de stockage)
  ou en backwardation (futures < spot : rendement d'opportunité / convenience yield) ;
- la vol d'un future AUGMENTE à l'approche de son échéance (effet Samuelson) ;
- on traite beaucoup de SPREADS : crack spread (pétrole -> produits raffinés),
  spark spread (gaz -> électricité), calendar spreads ;
- les consommateurs achètent en continu -> options ASIATIQUES (APO, Average Price Options).
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm

from .black_scholes import bs_price

__all__ = ["kirk_spread", "samuelson_vol", "apo_levy", "forward_with_convenience"]


def forward_with_convenience(S, T, r, storage=0.0, convenience=0.0):
    """F = S e^{(r + u - y) T} : u coût de stockage, y rendement d'opportunité."""
    return S * np.exp((r + storage - convenience) * T)


def kirk_spread(F1, F2, K, T, r, s1, s2, rho, option="call"):
    """Formule de Kirk (1995) : option sur l'écart F1 - F2 (strike K).

    On approxime F2 + K par un actif log-normal :
        sigma^2 = s1^2 - 2 rho s1 s2 F2/(F2+K) + (s2 F2/(F2+K))^2
    puis Black avec F = F1/(F2+K). Exacte pour K = 0 (Margrabe).
    """
    a = F2 + K
    b = F2 / a
    s = np.sqrt(s1**2 - 2 * rho * s1 * s2 * b + (s2 * b) ** 2)
    v = s * np.sqrt(T)
    d1 = (np.log(F1 / a) + 0.5 * v * v) / v
    d2 = d1 - v
    df = np.exp(-r * T)
    call = df * (F1 * norm.cdf(d1) - a * norm.cdf(d2))
    if option == "call":
        return float(call)
    return float(call - df * (F1 - F2 - K))  # parité


def samuelson_vol(sigma_inf, sigma_0, lam, T_opt, T_fut):
    """Vol implicite moyenne d'une option d'échéance T_opt sur un future d'échéance T_fut,
    quand la vol instantanée vaut sigma(t) = sigma_inf + (sigma_0 - sigma_inf) e^{-lam (T_fut - t)}.
    Vol implicite = sqrt( (1/T_opt) intégrale_0^{T_opt} sigma(t)^2 dt )."""
    t = np.linspace(0, T_opt, 2001)
    sig = sigma_inf + (sigma_0 - sigma_inf) * np.exp(-lam * (T_fut - t))
    trapz = getattr(np, "trapezoid", None) or np.trapz
    return float(np.sqrt(trapz(sig**2, t) / T_opt))


def apo_levy(F, K, T, r, sigma, n_fix=None, option="call"):
    """Option asiatique arithmétique sur un future (APO) — approximation de Lévy (1992) :
    la moyenne est approchée par une log-normale de mêmes deux premiers moments.
    Moyenne continue sur [0, T] si n_fix est None, sinon n_fix fixings équidistants."""
    if n_fix is None:
        M2 = 2 * F * F * (np.exp(sigma**2 * T) - 1 - sigma**2 * T) / (sigma**4 * T * T)
    else:
        t = np.linspace(T / n_fix, T, n_fix)
        tt = np.minimum.outer(t, t)
        M2 = F * F * np.exp(sigma**2 * tt).mean()
    M1 = F
    s_eff = np.sqrt(np.log(M2 / M1**2) / T)
    return float(bs_price(M1, K, T, r, s_eff, r, option)), float(s_eff)
