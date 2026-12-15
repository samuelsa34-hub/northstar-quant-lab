"""
dividends.py — Dividendes discrets, exercice anticipé, dividende implicite, coût d'emprunt.
==========================================================================================

Les actions versent des dividendes DISCRETS (montant D à une date t_D), pas un
rendement continu q. Conséquences :
- le spot baisse d'environ D au détachement : les calls perdent, les puts gagnent ;
- un call américain peut être exercé la veille du détachement ;
- la parité call-put contient la valeur actualisée des dividendes : on peut en
  déduire le DIVIDENDE IMPLICITE que price le marché ;
- le coût d'emprunt des titres (repo / borrow) agit comme un dividende de plus.

Modèle "escrowed dividend" (Hull ch. 15) : le spot = partie risquée S* + valeur
actualisée des dividendes à venir (certains). On applique Black-Scholes à S*.
"""
from __future__ import annotations

import numpy as np

from .black_scholes import bs_price

__all__ = ["pv_dividends", "bs_escrowed", "crr_discrete_dividends", "implied_dividend",
           "early_exercise_check", "forward_with_dividends"]


def pv_dividends(divs, r, T):
    """Valeur actualisée des dividendes (t_i, D_i) tombant avant T."""
    return float(sum(D * np.exp(-r * t) for t, D in divs if 0 < t <= T))


def forward_with_dividends(S, divs, r, T, borrow=0.0):
    """Forward = (S - PV(div)) e^{(r - b) T}, b = coût d'emprunt (repo) des titres."""
    return (S - pv_dividends(divs, r, T)) * np.exp((r - borrow) * T)


def bs_escrowed(S, K, T, r, sigma, divs, option="call", borrow=0.0):
    """Black-Scholes européen avec dividendes discrets (spot ajusté)."""
    return float(bs_price(S - pv_dividends(divs, r, T), K, T, r, sigma, borrow, option))


def crr_discrete_dividends(S, K, T, r, sigma, divs, steps=500, option="call", american=True):
    """Arbre CRR sur la partie risquée S* ; à chaque nœud le spot réel = S* + PV(dividendes
    restants). Exercice anticipé testé sur le spot réel. Renvoie prix et dates d'exercice."""
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt)); d = 1 / u
    p = (np.exp(r * dt) - d) / (u - d); disc = np.exp(-r * dt)
    sign = 1 if option == "call" else -1
    S0 = S - pv_dividends(divs, r, T)

    def pv_rem(t):
        return sum(D * np.exp(-r * (td - t)) for td, D in divs if t < td <= T)

    j = np.arange(steps + 1)
    V = np.maximum(sign * (S0 * u**j * d**(steps - j) - K), 0.0)
    ex_times = set()
    for i in range(steps - 1, -1, -1):
        V = disc * (p * V[1:] + (1 - p) * V[:-1])
        if american:
            t = i * dt
            spot = S0 * u**np.arange(i + 1) * d**(i - np.arange(i + 1)) + pv_rem(t)
            ex = sign * (spot - K)
            if np.any(ex > V):
                ex_times.add(round(t, 4))
            V = np.maximum(V, ex)
    return {"price": float(V[0]), "exercise_times": sorted(ex_times)}


def implied_dividend(C, P, S, K, T, r):
    """Parité avec dividendes : C - P = S - PV(div) - K e^{-rT}
    => PV(div) implicite = S - K e^{-rT} - (C - P). (Le marché y met aussi le coût d'emprunt.)"""
    return float(S - K * np.exp(-r * T) - (C - P))


def early_exercise_check(D, K, r, dt_to_next, time_value_after=0.0):
    """Règle de Merton : exercer un call américain juste avant un dividende D n'est
    potentiellement optimal que si D > K (1 - e^{-r dt}) (intérêts perdus sur le strike)
    + la valeur temps abandonnée."""
    threshold = K * (1 - np.exp(-r * dt_to_next)) + time_value_after
    return {"dividend": D, "threshold": float(threshold), "exercise_may_be_optimal": bool(D > threshold)}
