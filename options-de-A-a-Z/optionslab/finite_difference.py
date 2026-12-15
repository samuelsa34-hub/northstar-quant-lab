"""
finite_difference.py — Résolution numérique de l'EDP de Black-Scholes.
======================================================================

EDP (en temps restant tau = T - t) :
    dV/dtau = 1/2 sigma^2 S^2 V_SS + (r - q) S V_S - r V

On discrétise S sur une grille [0, S_max] et tau sur [0, T].
Crank-Nicolson = moyenne 50/50 du schéma explicite et implicite :
- inconditionnellement stable (contrairement à l'explicite),
- précision O(dS^2, dtau^2).
Pour une américaine, on impose V >= payoff à chaque pas (projection, méthode
simple et robuste pour un cours ; PSOR est la version "propre").

Avantage vs arbre : on obtient le prix pour TOUS les spots de la grille d'un
coup, et les grecques delta/gamma par différences sur la grille.
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import solve_banded

__all__ = ["crank_nicolson"]


def crank_nicolson(S0, K, T, r, sigma, q=0.0, option="call", american=False,
                   n_s=400, n_t=400, s_max_mult=4.0, return_grid=False):
    S_max = s_max_mult * max(S0, K)
    dS = S_max / n_s
    dt = T / n_t
    S = np.linspace(0, S_max, n_s + 1)
    sign = 1 if option == "call" else -1
    payoff = np.maximum(sign * (S - K), 0)
    V = payoff.copy()
    i = np.arange(1, n_s)
    a = 0.25 * dt * (sigma**2 * i**2 - (r - q) * i)
    b = -0.5 * dt * (sigma**2 * i**2 + r)
    c = 0.25 * dt * (sigma**2 * i**2 + (r - q) * i)
    # Matrice implicite (gauche) en format bande
    ab = np.zeros((3, n_s - 1))
    ab[0, 1:] = -c[:-1]
    ab[1, :] = 1 - b
    ab[2, :-1] = -a[1:]
    for k in range(1, n_t + 1):
        tau = k * dt
        rhs = a * V[:-2] + (1 + b) * V[1:-1] + c * V[2:]
        # conditions aux bords
        if option == "call":
            lo, hi = 0.0, S_max * np.exp(-q * tau) - K * np.exp(-r * tau)
        else:
            lo, hi = K * np.exp(-r * tau), 0.0
        if american:
            lo = max(lo, payoff[0]); hi = max(hi, payoff[-1])
        rhs[0] += a[0] * lo
        rhs[-1] += c[-1] * hi
        V[1:-1] = solve_banded((1, 1), ab, rhs)
        V[0], V[-1] = lo, hi
        if american:
            V = np.maximum(V, payoff)
    price = float(np.interp(S0, S, V))
    if return_grid:
        return price, S, V
    return price
