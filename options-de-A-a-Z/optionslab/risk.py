"""
risk.py — Gérer un BOOK d'options comme sur un desk.
====================================================

Un trader ne regarde pas option par option : il regarde l'agrégat de son
book (delta, gamma, vega, theta en devise), des matrices de scénarios
spot x vol, et chaque matin le "P&L explain" (d'où vient le P&L d'hier ?).

P&L explain (développement de Taylor) :
  dV ≈ Delta dS + 1/2 Gamma dS^2 + Vega dsigma + Theta dt + Vanna dS dsigma
       + 1/2 Volga dsigma^2 + Rho dr
  "Inexpliqué" = P&L réel (full reval) - P&L expliqué. Un inexpliqué important
  = grecque manquante, mauvais marquage ou move trop gros pour Taylor.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .black_scholes import bs_price
from . import greeks as G

__all__ = ["Position", "Book"]


@dataclass
class Position:
    kind: str          # 'call' | 'put' | 'stock'
    qty: float         # nombre de contrats (+ achat / - vente)
    K: float = 0.0
    T: float = 0.25
    sigma: float = 0.2
    multiplier: float = 100.0  # quotité (100 actions par contrat US, 10 sur Euronext...)

    def value(self, S, r, q=0.0, dvol=0.0, dt=0.0):
        if self.kind == "stock":
            return self.qty * S
        tau = max(self.T - dt, 1e-10)
        return self.qty * self.multiplier * bs_price(S, self.K, tau, r, self.sigma + dvol, q, self.kind)


class Book:
    def __init__(self, positions, S, r=0.03, q=0.0):
        self.positions, self.S, self.r, self.q = list(positions), S, r, q

    def value(self, S=None, dvol=0.0, dt=0.0, r=None):
        S = self.S if S is None else S
        r = self.r if r is None else r
        return sum(p.value(S, r, self.q, dvol, dt) for p in self.positions)

    def greeks(self):
        """Grecques agrégées, en unités desk :
        delta (en actions), cash_delta (devise), gamma (actions par +1 de spot),
        gamma_1pct (variation du delta en devise pour +1 % de spot), vega (devise / pt de vol),
        theta (devise / jour), vanna, volga."""
        S, r, q = self.S, self.r, self.q
        tot = dict(delta=0.0, gamma=0.0, vega=0.0, theta=0.0, rho=0.0, vanna=0.0, volga=0.0)
        for p in self.positions:
            if p.kind == "stock":
                tot["delta"] += p.qty
                continue
            m = p.qty * p.multiplier
            tot["delta"] += m * G.delta(S, p.K, p.T, r, p.sigma, q, p.kind)
            tot["gamma"] += m * G.gamma(S, p.K, p.T, r, p.sigma, q)
            tot["vega"] += m * G.vega(S, p.K, p.T, r, p.sigma, q)
            tot["theta"] += m * G.theta(S, p.K, p.T, r, p.sigma, q, p.kind)
            tot["rho"] += m * G.rho(S, p.K, p.T, r, p.sigma, q, p.kind)
            tot["vanna"] += m * G.vanna(S, p.K, p.T, r, p.sigma, q)
            tot["volga"] += m * G.volga(S, p.K, p.T, r, p.sigma, q)
        tot = {k: float(v) for k, v in tot.items()}
        tot["cash_delta"] = tot["delta"] * S
        tot["gamma_1pct_cash"] = tot["gamma"] * S * 0.01 * S  # var. du cash delta pour +1 %
        return tot

    def scenario_matrix(self, spot_moves=(-0.2, -0.1, -0.05, 0, 0.05, 0.1, 0.2),
                        vol_moves=(-0.05, 0, 0.05, 0.10), dt=0.0):
        """Matrice P&L (full revaluation) : lignes = chocs de vol, colonnes = chocs de spot.

        C'est LA grille que regarde un risk manager : elle révèle les risques
        non linéaires que les grecques (locales) cachent, ex. un short put
        spread 1x2 qui a l'air inoffensif jusqu'à -15 %.
        """
        base = self.value()
        M = np.array([[self.value(self.S * (1 + ds), dv, dt) - base for ds in spot_moves]
                      for dv in vol_moves])
        return M, list(spot_moves), list(vol_moves)

    def pnl_explain(self, S_new, dvol, dt_days=1, dr=0.0):
        """Décompose le P&L entre aujourd'hui et demain (S_new, vol + dvol, dt jours)."""
        g = self.greeks()
        dS = S_new - self.S
        dt = dt_days / 365
        parts = {
            "delta": g["delta"] * dS,
            "gamma": 0.5 * g["gamma"] * dS**2,
            "vega": g["vega"] * dvol * 100,
            "theta": g["theta"] * dt_days,
            "vanna": g["vanna"] * dS * dvol * 100,
            "volga": 0.5 * g["volga"] * (dvol * 100) ** 2,
            "rho": g["rho"] * dr * 100,
        }
        actual = self.value(S_new, dvol, dt, self.r + dr) - self.value()
        parts["expliqué"] = sum(parts.values())
        parts["réel (full reval)"] = actual
        parts["inexpliqué"] = actual - parts["expliqué"]
        return {k: float(v) for k, v in parts.items()}

    def historical_var(self, returns, vol_changes=None, alpha=0.99):
        """VaR historique full-reval à 1 jour : on rejoue les rendements passés du spot
        (et éventuellement les variations de vol) sur le book actuel."""
        base = self.value()
        vol_changes = np.zeros_like(returns) if vol_changes is None else vol_changes
        pnls = np.array([self.value(self.S * (1 + r_), dv, 1 / 365) - base
                         for r_, dv in zip(returns, vol_changes)])
        var = -np.percentile(pnls, 100 * (1 - alpha))
        es = -pnls[pnls <= -var].mean() if np.any(pnls <= -var) else var
        return {"VaR": float(var), "ES": float(es), "pnls": pnls}
