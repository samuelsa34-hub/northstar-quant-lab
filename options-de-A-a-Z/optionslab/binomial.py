"""
binomial.py — Arbres binomiaux (Cox-Ross-Rubinstein) et trinomiaux.
===================================================================

Pourquoi un arbre ? C'est la façon la plus intuitive de comprendre le pricing
risque-neutre, et la méthode standard pour les options AMÉRICAINES (exercice
anticipé possible).

Principe sur une période de durée dt :
    le spot monte : S -> S u     ou descend : S -> S d,  avec d = 1/u
On réplique l'option avec Delta actions + B cash :
    Delta = (V_u - V_d) / (S u - S d)
=> V = e^{-r dt} [ p V_u + (1 - p) V_d ],   p = (e^{(r - q) dt} - d) / (u - d)

p n'est PAS la vraie probabilité de hausse : c'est la probabilité
"risque-neutre", celle qui rend le prix actualisé de l'action martingale.

CRR : u = e^{sigma sqrt(dt)} -> l'arbre reproduit la variance sigma^2 dt et
converge vers Black-Scholes quand le nombre de pas N -> infini (erreur ~ 1/N,
avec des oscillations ; d'où l'astuce de moyenne N et N+1).
"""
from __future__ import annotations

import numpy as np

__all__ = ["crr_price", "crr_tree", "trinomial_price", "one_step_replication"]


def one_step_replication(S, K, u, d, r, dt, option="call"):
    """Exemple pédagogique à UNE période : renvoie delta, cash, prix, p.

    Montre que le prix vient de la réplication (pas d'espérance "réelle").
    """
    pay = (lambda x: max(x - K, 0)) if option == "call" else (lambda x: max(K - x, 0))
    Vu, Vd = pay(S * u), pay(S * d)
    delta = (Vu - Vd) / (S * u - S * d)
    cash = (Vu - delta * S * u) * np.exp(-r * dt)  # B tel que delta*S*u + B e^{r dt} = Vu
    price = delta * S + cash
    p = (np.exp(r * dt) - d) / (u - d)
    return {"delta": delta, "cash": cash, "price": price, "p_rn": p,
            "price_via_p": np.exp(-r * dt) * (p * Vu + (1 - p) * Vd)}


def crr_price(S, K, T, r, sigma, q=0.0, steps=500, option="call", american=False,
              return_greeks=False):
    """Prix CRR européen ou américain (+ delta, gamma, theta lus dans l'arbre).

    Algorithme (backward induction) :
      1. valeurs à maturité : payoff(S u^j d^{N-j})
      2. on remonte : V = e^{-r dt} (p V_up + (1-p) V_down)
      3. si américaine : V = max(V, valeur d'exercice immédiat)
    Complexité O(N^2), mémoire O(N) (on écrase le vecteur à chaque pas).
    """
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt))
    d = 1.0 / u
    disc = np.exp(-r * dt)
    p = (np.exp((r - q) * dt) - d) / (u - d)
    if not 0 < p < 1:
        raise ValueError("Probabilité risque-neutre hors ]0,1[ : augmente le nombre de pas")
    j = np.arange(steps + 1)
    ST = S * u**j * d**(steps - j)
    sign = 1.0 if option == "call" else -1.0
    V = np.maximum(sign * (ST - K), 0.0)
    store = {}
    for i in range(steps - 1, -1, -1):
        V = disc * (p * V[1:] + (1 - p) * V[:-1])
        if american:
            Si = S * u**np.arange(i + 1) * d**(i - np.arange(i + 1))
            V = np.maximum(V, sign * (Si - K))
        if i in (1, 2):
            store[i] = V.copy()
    if not return_greeks:
        return float(V[0])
    # Grecques "gratuites" lues dans l'arbre
    S1 = np.array([S * d, S * u])
    S2 = np.array([S * d * d, S, S * u * u])
    V1, V2 = store[1], store[2]
    delta = (V1[1] - V1[0]) / (S1[1] - S1[0])
    g_up = (V2[2] - V2[1]) / (S2[2] - S2[1])
    g_dn = (V2[1] - V2[0]) / (S2[1] - S2[0])
    gamma = (g_up - g_dn) / (0.5 * (S2[2] - S2[0]))
    theta = (V2[1] - V[0]) / (2 * dt) / 365.0
    return {"price": float(V[0]), "delta": delta, "gamma": gamma, "theta_per_day": theta}


def crr_tree(S, K, T, r, sigma, q=0.0, steps=4, option="call", american=False):
    """Renvoie l'arbre complet (spots et valeurs) pour l'affichage pédagogique."""
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt)); d = 1 / u
    p = (np.exp((r - q) * dt) - d) / (u - d); disc = np.exp(-r * dt)
    sign = 1.0 if option == "call" else -1.0
    spots = [S * u**np.arange(i + 1) * d**(i - np.arange(i + 1)) for i in range(steps + 1)]
    vals = [None] * (steps + 1)
    vals[-1] = np.maximum(sign * (spots[-1] - K), 0)
    exercised = [np.zeros(i + 1, bool) for i in range(steps + 1)]
    for i in range(steps - 1, -1, -1):
        cont = disc * (p * vals[i + 1][1:] + (1 - p) * vals[i + 1][:-1])
        if american:
            ex = sign * (spots[i] - K)
            exercised[i] = ex > cont
            cont = np.maximum(cont, ex)
        vals[i] = cont
    return {"u": u, "d": d, "p": p, "spots": spots, "values": vals, "early_exercise": exercised}


def trinomial_price(S, K, T, r, sigma, q=0.0, steps=300, option="call", american=False):
    """Arbre trinomial (Boyle) : hausse / milieu / baisse. Converge plus régulièrement."""
    dt = T / steps
    u = np.exp(sigma * np.sqrt(2 * dt))
    a = np.exp((r - q) * dt / 2)
    b, c = np.exp(sigma * np.sqrt(dt / 2)), np.exp(-sigma * np.sqrt(dt / 2))
    pu = ((a - c) / (b - c)) ** 2
    pd = ((b - a) / (b - c)) ** 2
    pm = 1 - pu - pd
    disc = np.exp(-r * dt)
    sign = 1.0 if option == "call" else -1.0
    k = np.arange(-steps, steps + 1)
    V = np.maximum(sign * (S * u**k - K), 0.0)
    for i in range(steps - 1, -1, -1):
        V = disc * (pu * V[2:] + pm * V[1:-1] + pd * V[:-2])
        if american:
            ki = np.arange(-i, i + 1)
            V = np.maximum(V, sign * (S * u**ki - K))
    return float(V[0])
