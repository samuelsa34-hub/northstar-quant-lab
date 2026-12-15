"""
margin.py — Marges d'une chambre de compensation : approche SPAN et approche type Prisma.
========================================================================================

Le VENDEUR d'options dépose une marge initiale (il porte le risque) ; toutes les
positions sont marquées au marché chaque jour (marge de variation).

1) SPAN (CME, historiquement utilisé par de nombreuses chambres) : on revalorise le
   portefeuille sur 16 scénarios standard :
     prix : 0, ±1/3, ±2/3, ±3/3 de l'intervalle de balayage (scan range), chacun avec
            vol en hausse et en baisse (14 scénarios),
     + 2 scénarios extrêmes ±2 x scan range dont on ne retient qu'une fraction (35 %).
   Risque de balayage = pire perte. (Simplification pédagogique : on omet les
   crédits inter-mois et inter-produits.)

2) Eurex Clearing Prisma : approche portefeuille par "liquidation groups". Le risque
   de marché combine une simulation historique filtrée (FHS : les rendements passés
   sont re-normalisés par la vol actuelle, modèle EWMA) et des scénarios de période de
   stress, sur une période de liquidation (MPOR) de plusieurs jours.
   Ici : une version pédagogique (VaR/ES FHS + plancher de stress).
"""
from __future__ import annotations

import numpy as np

from .black_scholes import bs_price

__all__ = ["portfolio_value", "span_scenarios", "fhs_margin"]


def portfolio_value(positions, S, r, dvol=0.0, dt=0.0):
    """positions : liste de dicts {kind, qty, K, T, sigma, mult}."""
    v = 0.0
    for p in positions:
        m = p.get("mult", 1.0)
        if p["kind"] == "future":
            v += p["qty"] * m * (S - p.get("K", 0.0))
        else:
            v += p["qty"] * m * bs_price(S, p["K"], max(p["T"] - dt, 1e-8), r, max(p["sigma"] + dvol, 1e-4), 0.0, p["kind"])
    return float(v)


def span_scenarios(positions, S, r, scan_pct=0.12, vol_scan=0.04, extreme_mult=2.0, extreme_cover=0.35):
    """Les 16 scénarios SPAN. Retourne la table (variation de prix, vol, P&L) et la marge."""
    base = portfolio_value(positions, S, r)
    rows = []
    for frac in (0, 1 / 3, 2 / 3, 1):
        for sgn in ((1,) if frac == 0 else (1, -1)):
            for dv in (vol_scan, -vol_scan):
                ds = sgn * frac * scan_pct
                rows.append({"dS": ds, "dvol": dv, "pnl": portfolio_value(positions, S * (1 + ds), r, dv) - base, "weight": 1.0})
    for sgn in (1, -1):
        ds = sgn * extreme_mult * scan_pct
        pnl = portfolio_value(positions, S * (1 + ds), r) - base
        rows.append({"dS": ds, "dvol": 0.0, "pnl": pnl * extreme_cover, "weight": extreme_cover})
    margin = max(0.0, -min(r_["pnl"] for r_ in rows))
    return {"scenarios": rows, "scan_risk": margin}


def fhs_margin(positions, S, r, returns, lam=0.94, mpor=2, alpha=0.99, stress_returns=None):
    """Marge type Prisma (pédagogique).
    1. vol EWMA de la série ; 2. rendements filtrés r_t x sigma_actuelle / sigma_t ;
    3. rendements sur MPOR jours (somme glissante) ; 4. revalorisation complète ;
    5. ES au niveau alpha, plancher = ES des rendements de stress (non filtrés)."""
    ret = np.asarray(returns, float)
    var = np.empty_like(ret); var[0] = ret[:30].var() if len(ret) > 30 else ret.var()
    for t in range(1, len(ret)):
        var[t] = lam * var[t - 1] + (1 - lam) * ret[t - 1] ** 2
    cur = lam * var[-1] + (1 - lam) * ret[-1] ** 2
    filt = ret * np.sqrt(cur / var)
    mp = np.convolve(filt, np.ones(mpor), "valid")
    base = portfolio_value(positions, S, r)
    pnl = np.array([portfolio_value(positions, S * np.exp(x), r, 0.0, mpor / 365) - base for x in mp])

    def es(x):
        q = np.quantile(x, 1 - alpha)
        return float(-x[x <= q].mean())

    out = {"ES_filtered": es(pnl), "VaR_filtered": float(-np.quantile(pnl, 1 - alpha)), "pnl": pnl,
           "current_daily_vol": float(np.sqrt(cur))}
    if stress_returns is not None:
        sm = np.convolve(np.asarray(stress_returns, float), np.ones(mpor), "valid")
        sp = np.array([portfolio_value(positions, S * np.exp(x), r, 0.0, mpor / 365) - base for x in sm])
        out["ES_stress"] = es(sp)
    out["margin"] = max(out["ES_filtered"], out.get("ES_stress", 0.0))
    return out
