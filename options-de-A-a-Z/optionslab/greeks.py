"""
greeks.py — Les sensibilités ("grecques") d'une option européenne BSM.
======================================================================

Une grecque = une dérivée partielle du prix par rapport à un paramètre.
C'est le "tableau de bord" du trader : elle dit ce que tu gagnes/perds si
un paramètre bouge, toutes choses égales par ailleurs.

Conventions d'unités utilisées ici (et sur la plupart des desks) :
- delta  : dV/dS                         [sans unité, entre 0 et 1 pour un call]
- gamma  : d2V/dS2                       [1/devise] -> variation du delta pour +1 de spot
- vega   : dV/dsigma pour +1 POINT de vol (sigma + 0.01)   [devise par point de vol]
- theta  : dV/dt pour 1 JOUR calendaire qui passe (T diminue de 1/365) [devise/jour]
- rho    : dV/dr pour +1 % de taux (r + 0.01)              [devise par 1 %]
- vanna  : d2V/dS dsigma (par point de vol)                [delta par point de vol]
- volga  : d2V/dsigma2 (vomma), par point de vol au carré  [devise par point^2]
- charm  : d(delta)/dt (par jour)                          [delta par jour]
- speed  : d(gamma)/dS
Les versions "brutes" (dérivées mathématiques non mises à l'échelle) sont
disponibles avec scaled=False.
"""
from __future__ import annotations

import numpy as np

from .black_scholes import N, bs_price, d1_d2, n

__all__ = ["greeks", "delta", "gamma", "vega", "theta", "rho",
           "vanna", "volga", "charm", "speed", "numerical_greeks",
           "dollar_gamma", "cash_delta"]


def delta(S, K, T, r, sigma, q=0.0, option="call"):
    """Delta = dV/dS.

    Call : e^{-qT} N(d1)      (entre 0 et e^{-qT})
    Put  : e^{-qT} (N(d1) - 1) (entre -e^{-qT} et 0)

    Usage desk : nombre d'actions à vendre (call long) pour être neutre au
    premier ordre. Un delta de 0.55 sur 100 calls x 100 de quotité = 5 500
    actions de "delta équivalent".
    """
    d1, _ = d1_d2(S, K, T, r, sigma, q)
    dfq = np.exp(-q * np.asarray(T))
    return dfq * N(d1) if option == "call" else dfq * (N(d1) - 1.0)


def gamma(S, K, T, r, sigma, q=0.0):
    """Gamma = d2V/dS2 = e^{-qT} n(d1) / (S sigma sqrt T). Identique call/put.

    Pourquoi identique ? Parité : C - P = S e^{-qT} - K e^{-rT} est LINÉAIRE en S,
    sa dérivée seconde est nulle, donc gamma(C) = gamma(P).
    Gamma est maximal près de la monnaie et explose quand T -> 0 (risque de pin).
    """
    d1, _ = d1_d2(S, K, T, r, sigma, q)
    return np.exp(-q * T) * n(d1) / (S * sigma * np.sqrt(T))


def vega(S, K, T, r, sigma, q=0.0, scaled=True):
    """Vega = dV/dsigma = S e^{-qT} n(d1) sqrt(T). Identique call/put.

    scaled=True -> pour +1 point de vol (divisé par 100).
    Vega croît avec sqrt(T) : les options longues sont des "produits de vol".
    """
    d1, _ = d1_d2(S, K, T, r, sigma, q)
    v = S * np.exp(-q * T) * n(d1) * np.sqrt(T)
    return v / 100.0 if scaled else v


def theta(S, K, T, r, sigma, q=0.0, option="call", scaled=True):
    """Theta = dV/dt (temps calendaire qui passe, donc -dV/dT).

    Call : -S e^{-qT} n(d1) sigma / (2 sqrt T) - r K e^{-rT} N(d2) + q S e^{-qT} N(d1)
    Put  : -S e^{-qT} n(d1) sigma / (2 sqrt T) + r K e^{-rT} N(-d2) - q S e^{-qT} N(-d1)

    scaled=True -> par jour calendaire (divisé par 365).
    Le premier terme (le plus gros) est le "coût du gamma" : c'est le loyer
    que paie l'acheteur d'option pour détenir de la convexité.
    """
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    dfq, dfr = np.exp(-q * T), np.exp(-r * T)
    common = -S * dfq * n(d1) * sigma / (2 * np.sqrt(T))
    if option == "call":
        th = common - r * K * dfr * N(d2) + q * S * dfq * N(d1)
    else:
        th = common + r * K * dfr * N(-d2) - q * S * dfq * N(-d1)
    return th / 365.0 if scaled else th


def rho(S, K, T, r, sigma, q=0.0, option="call", scaled=True):
    """Rho = dV/dr.

    Call : K T e^{-rT} N(d2)  (positif : taux hauts -> strike actualisé plus faible)
    Put  : -K T e^{-rT} N(-d2)
    scaled=True -> pour +1 % de taux.
    """
    _, d2 = d1_d2(S, K, T, r, sigma, q)
    dfr = np.exp(-r * T)
    rh = K * T * dfr * N(d2) if option == "call" else -K * T * dfr * N(-d2)
    return rh / 100.0 if scaled else rh


def vanna(S, K, T, r, sigma, q=0.0, scaled=True):
    """Vanna = d(delta)/dsigma = d(vega)/dS = -e^{-qT} n(d1) d2 / sigma.

    Usage : comment ton delta bouge quand la vol bouge. Clé pour les risk
    reversals (skew) et quand spot et vol sont corrélés (equity : spot baisse,
    vol monte).
    """
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    va = -np.exp(-q * T) * n(d1) * d2 / sigma
    return va / 100.0 if scaled else va


def volga(S, K, T, r, sigma, q=0.0, scaled=True):
    """Volga (vomma) = d(vega)/dsigma = vega * d1 d2 / sigma.

    Positive pour les options hors de la monnaie : leur vega augmente quand
    la vol monte -> convexité en vol. C'est pourquoi les ailes du smile sont
    "chères" (prime de volga).
    """
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    v = S * np.exp(-q * T) * n(d1) * np.sqrt(T)
    vg = v * d1 * d2 / sigma
    return vg / 1e4 if scaled else vg


def charm(S, K, T, r, sigma, q=0.0, option="call", scaled=True):
    """Charm = d(delta)/dt (dérive du delta avec le temps qui passe).

    Usage : explique pourquoi ton hedge "glisse" le week-end même si le spot
    ne bouge pas. Un call OTM voit son delta baisser avec le temps.
    """
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    dfq = np.exp(-q * T)
    sqT = np.sqrt(T)
    core = dfq * n(d1) * (2 * (r - q) * T - d2 * sigma * sqT) / (2 * T * sigma * sqT)
    if option == "call":
        ch = q * dfq * N(d1) - core
    else:
        ch = -q * dfq * N(-d1) - core
    return ch / 365.0 if scaled else ch


def speed(S, K, T, r, sigma, q=0.0):
    """Speed = d(gamma)/dS = -gamma/S * (1 + d1 / (sigma sqrt T))."""
    d1, _ = d1_d2(S, K, T, r, sigma, q)
    g = gamma(S, K, T, r, sigma, q)
    return -g / S * (1 + d1 / (sigma * np.sqrt(T)))


def dollar_gamma(S, K, T, r, sigma, q=0.0):
    """Gamma "cash" : P&L dû au gamma pour un mouvement de 1 % du spot.

    Convention retenue : P&L de gamma pour un move de 1 % du spot
        = 1/2 * Gamma * (0.01 S)^2
    C'est la mesure qui permet d'ADDITIONNER le gamma de sous-jacents différents.
    """
    return 0.5 * gamma(S, K, T, r, sigma, q) * (0.01 * S) ** 2


def cash_delta(S, K, T, r, sigma, q=0.0, option="call"):
    """Delta en devise = delta * S : exposition équivalente en montant d'actions."""
    return delta(S, K, T, r, sigma, q, option) * S


def greeks(S, K, T, r, sigma, q=0.0, option="call"):
    """Toutes les grecques (convention desk) dans un dictionnaire."""
    return {
        "price": bs_price(S, K, T, r, sigma, q, option),
        "delta": delta(S, K, T, r, sigma, q, option),
        "gamma": gamma(S, K, T, r, sigma, q),
        "vega": vega(S, K, T, r, sigma, q),
        "theta": theta(S, K, T, r, sigma, q, option),
        "rho": rho(S, K, T, r, sigma, q, option),
        "vanna": vanna(S, K, T, r, sigma, q),
        "volga": volga(S, K, T, r, sigma, q),
        "charm": charm(S, K, T, r, sigma, q, option),
    }


def numerical_greeks(pricer, S, sigma, T, r, h_s=None, h_v=1e-4, h_t=1/365, h_r=1e-4, **kw):
    """Grecques par différences finies pour N'IMPORTE quel pricer(S, sigma, T, r).

    C'est ce que font les systèmes de risque pour les produits exotiques sans
    formule fermée ("bump and reprice"). Les chocs sont centrés pour une erreur
    en O(h^2).
    """
    h_s = h_s or 1e-3 * S
    p0 = pricer(S, sigma, T, r, **kw)
    up, dn = pricer(S + h_s, sigma, T, r, **kw), pricer(S - h_s, sigma, T, r, **kw)
    return {
        "price": p0,
        "delta": (up - dn) / (2 * h_s),
        "gamma": (up - 2 * p0 + dn) / h_s**2,
        "vega": (pricer(S, sigma + h_v, T, r, **kw) - pricer(S, sigma - h_v, T, r, **kw)) / (2 * h_v) / 100,
        "theta": (pricer(S, sigma, T - h_t, r, **kw) - p0) / (h_t * 365),
        "rho": (pricer(S, sigma, T, r + h_r, **kw) - pricer(S, sigma, T, r - h_r, **kw)) / (2 * h_r) / 100,
    }
