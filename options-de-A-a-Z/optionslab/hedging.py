"""
hedging.py — Delta-hedging dynamique et décomposition du P&L.
=============================================================

LA formule du trader d'options (P&L d'un call long, couvert en delta à la vol
implicite sigma_i, sur un pas de temps dt, quand le spot bouge de dS) :

    dP&L ≈ 1/2 Gamma (dS)^2  +  Theta dt
         ≈ 1/2 Gamma S^2 [ (dS/S)^2 - sigma_i^2 dt ]
         = 1/2 Gamma S^2 ( sigma_realisee^2 - sigma_i^2 ) dt

Lecture : tu es long gamma -> tu gagnes si la vol RÉALISÉE dépasse la vol
IMPLICITE que tu as payée. Le theta est exactement le loyer du gamma au
niveau de vol implicite. C'est l'équilibre "gamma vs theta".

Ce module simule cela et montre :
- l'erreur de couverture discrète (∝ 1/sqrt(nb de rebalancements)),
- l'impact des coûts de transaction,
- la dépendance du P&L au CHEMIN (le gamma n'est pas uniforme : un move
  violent quand l'option est ATM pèse plus que loin de la monnaie).
"""
from __future__ import annotations

import numpy as np

from .black_scholes import bs_price
from .greeks import delta as bs_delta, gamma as bs_gamma

__all__ = ["simulate_delta_hedge", "hedge_pnl_distribution", "gamma_theta_breakeven_move"]


def gamma_theta_breakeven_move(sigma_implied, days=1, year=365):
    """Mouvement (en %) qui équilibre gamma et theta sur `days` jours.

    1/2 Gamma S^2 x^2 = 1/2 Gamma S^2 sigma^2 dt  =>  x = sigma sqrt(dt)
    Avec sigma = 16 % et dt = 1/256 -> breakeven ~ 1 % par jour.
    """
    return sigma_implied * np.sqrt(days / year)


def simulate_delta_hedge(S0=100.0, K=100.0, T=0.25, r=0.0, q=0.0, sigma_implied=0.20,
                         sigma_realized=0.20, n_rebal=63, position=+1, option="call",
                         tc_bps=0.0, seed=None, path=None, mu=0.0):
    """Simule UNE trajectoire de delta-hedge.

    position = +1 : on ACHÈTE l'option (long gamma) et on vend delta actions.
    position = -1 : on VEND l'option (short gamma) et on achète delta actions.
    tc_bps : coût de transaction en points de base du nominal échangé.
    Le spot suit un GBM de vol sigma_realized sous la probabilité réelle (drift mu) ;
    ou bien on passe une trajectoire `path` (n_rebal+1 points).

    Retourne un dict avec le P&L final et sa décomposition gamma/theta approx.
    """
    rng = np.random.default_rng(seed)
    dt = T / n_rebal
    if path is None:
        z = rng.standard_normal(n_rebal)
        path = S0 * np.exp(np.cumsum(np.r_[0, (mu - q - 0.5 * sigma_realized**2) * dt
                                              + sigma_realized * np.sqrt(dt) * z]))
    S = np.asarray(path, float)
    times = np.linspace(0, T, n_rebal + 1)
    V0 = bs_price(S[0], K, T, r, sigma_implied, q, option)
    # Portefeuille : position * option - position * delta * action + cash
    d = bs_delta(S[0], K, T, r, sigma_implied, q, option)
    shares = -position * d
    cash = -position * V0 - shares * S[0] - tc_bps * 1e-4 * abs(shares) * S[0]
    gamma_pnl = theta_like = 0.0
    for i in range(1, n_rebal + 1):
        cash *= np.exp(r * dt)
        cash += shares * S[i - 1] * (np.exp(q * dt) - 1)  # dividendes reçus/payés
        tau = T - times[i]
        if tau > 1e-12:
            g = bs_gamma(S[i - 1], K, T - times[i - 1], r, sigma_implied, q)
            ret = S[i] / S[i - 1] - 1
            gamma_pnl += position * 0.5 * g * S[i - 1] ** 2 * ret**2
            theta_like -= position * 0.5 * g * S[i - 1] ** 2 * sigma_implied**2 * dt
            new_d = bs_delta(S[i], K, tau, r, sigma_implied, q, option)
            new_shares = -position * new_d
            trade = new_shares - shares
            cash -= trade * S[i] + tc_bps * 1e-4 * abs(trade) * S[i]
            shares = new_shares
    payoff = max(S[-1] - K, 0) if option == "call" else max(K - S[-1], 0)
    final = position * payoff + shares * S[-1] + cash
    return {"pnl": float(final), "gamma_pnl_approx": float(gamma_pnl),
            "theta_pnl_approx": float(theta_like), "premium": float(V0), "path": S}


def hedge_pnl_distribution(n_sims=2000, seed=0, **kw):
    """Distribution du P&L de couverture sur n_sims trajectoires.

    Résultats théoriques à retrouver :
    - si sigma_realized = sigma_implied : moyenne ~ 0, écart-type ∝ 1/sqrt(n_rebal)
    - si sigma_realized > sigma_implied et position = +1 : moyenne > 0
      ≈ vega * (sigma_r - sigma_i) en première approximation.
    """
    rng = np.random.default_rng(seed)
    pnls = np.array([simulate_delta_hedge(seed=int(rng.integers(1 << 31)), **kw)["pnl"]
                     for _ in range(n_sims)])
    return {"mean": float(pnls.mean()), "std": float(pnls.std(ddof=1)),
            "p5": float(np.percentile(pnls, 5)), "p95": float(np.percentile(pnls, 95)), "pnls": pnls}
