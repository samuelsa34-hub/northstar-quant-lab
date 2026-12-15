"""
vol_derivatives.py — La volatilité comme classe d'actifs.
=========================================================

Variance swap : à maturité, l'acheteur reçoit
        N_var x ( sigma_realisee^2 - K_var )
avec sigma_realisee^2 = (252/n) sum ln(S_i/S_{i-1})^2  (en vol^2, x 10 000 en "points").
On cote souvent en VEGA NOTIONAL : N_vega = N_var x 2 K_vol  (P&L ≈ N_vega x (sigma_r - K_vol)
pour de petits écarts).

Pourquoi un var swap est-il réplicable ? (Demeterfi, Derman, Kamal, Zou 1999)
Le "log contract" -2/T ln(S_T/F) a un payoff dont la couverture delta
dynamique rapporte exactement la variance réalisée. Et ce log contract se
réplique STATIQUEMENT par un strip d'options OTM pondérées en 1/K^2 :
        K_var = (2 e^{rT} / T) [ ∫_0^F P(K)/K^2 dK + ∫_F^∞ C(K)/K^2 dK ]
=> les puts OTM (vol élevée sur le skew equity) pèsent lourd : K_var > vol ATM^2.
C'est exactement la formule du VIX (CBOE), discrétisée.
"""
from __future__ import annotations

import numpy as np

from .black_scholes import bs_price

__all__ = ["variance_swap_strike", "vix_style_index", "realized_variance",
           "variance_swap_mtm", "vol_swap_convexity_adjustment"]


def variance_swap_strike(S, T, r, q, vol_fn, n_strikes=2000, k_min=0.05, k_max=5.0):
    """Strike juste d'un var swap (en VOL, ex. 0.215) par réplication sur un smile vol_fn(K)."""
    F = S * np.exp((r - q) * T)
    Ks = np.linspace(k_min * F, k_max * F, n_strikes)
    vols = np.array([vol_fn(k) for k in Ks])
    otm = np.where(Ks < F,
                   bs_price(S, Ks, T, r, vols, q, "put"),
                   bs_price(S, Ks, T, r, vols, q, "call"))
    trapz = getattr(np, "trapezoid", None) or np.trapz  # numpy < 2.0
    integral = trapz(otm / Ks**2, Ks)
    return float(np.sqrt(2 * np.exp(r * T) / T * integral))


def vix_style_index(strikes, call_prices, put_prices, F, T, r):
    """Formule discrète du VIX (méthodologie CBOE) sur une maturité.

    sigma^2 = 2/T sum_i (dK_i / K_i^2) e^{rT} Q(K_i) - 1/T (F/K0 - 1)^2
    où Q(K_i) = put si K_i < K0, call si K_i > K0, moyenne au strike K0 (premier strike <= F).
    """
    K = np.asarray(strikes, float)
    C, P = np.asarray(call_prices, float), np.asarray(put_prices, float)
    K0 = K[K <= F].max()
    Q = np.where(K < K0, P, np.where(K > K0, C, 0.5 * (C + P)))
    dK = np.gradient(K)
    var = 2 / T * np.sum(dK / K**2 * np.exp(r * T) * Q) - (F / K0 - 1) ** 2 / T
    return float(100 * np.sqrt(var))


def realized_variance(prices, ann=252):
    """Variance réalisée annualisée (convention var swap : moyenne NON centrée)."""
    lr = np.diff(np.log(np.asarray(prices, float)))
    return float(ann * np.mean(lr**2))


def variance_swap_mtm(K_vol, realized_var_so_far, implied_var_remaining, t_elapsed, T, r, vega_notional):
    """Valeur en cours de vie : la variance est ADDITIVE dans le temps.

    Var attendue totale = (t/T) var_réalisée + ((T-t)/T) var_implicite_restante
    MtM = N_var e^{-r(T-t)} [ var attendue - K_var ],  N_var = N_vega / (2 K_vol)
    """
    n_var = vega_notional / (2 * K_vol)
    exp_var = t_elapsed / T * realized_var_so_far + (T - t_elapsed) / T * implied_var_remaining
    return float(n_var * np.exp(-r * (T - t_elapsed)) * (exp_var - K_vol**2) * 1e4 / 100)


def vol_swap_convexity_adjustment(K_var_vol, var_of_variance):
    """Vol swap ≈ sqrt(K_var) - Var(V) / (8 K_var^{3/2})  (Jensen : E[sqrt V] <= sqrt(E[V])).

    Le strike de vol swap est TOUJOURS sous le strike de var swap (en vol).
    L'écart = prix de la convexité (vol de vol).
    """
    Kv = K_var_vol**2
    return float(K_var_vol - var_of_variance / (8 * Kv**1.5))
