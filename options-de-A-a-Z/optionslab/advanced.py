"""
advanced.py — Sujets avancés : convertibles, CVA, vol stochastique locale (SLV), attribution du skew,
couverture vanna-volga d'un book.
====================================================================================================
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm

from .black_scholes import bs_price
from . import greeks as G

__all__ = ["convertible_tf", "cva_option", "slv_leverage", "skew_pnl_attribution", "vv_hedge_weights"]


def convertible_tf(S, T, r, sigma, credit_spread, face=100.0, ratio=1.0, coupon=0.0, call_price=None,
                   put_price=None, steps=300, q=0.0):
    """Obligation convertible — modèle de Tsiveriotis-Fernandes (1998), arbre CRR.

    On sépare la valeur en deux composantes :
    - partie ACTION (ce qui sera payé en actions) : actualisée au taux sans risque r ;
    - partie DETTE (cash promis par l'émetteur) : actualisée à r + spread de crédit.
    À chaque nœud : conversion si ratio x S > valeur de détention ; call émetteur et
    put porteur optionnels. Renvoie prix, delta (actions), plancher obligataire et prime de conversion.
    """
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt)); d = 1 / u
    p = (np.exp((r - q) * dt) - d) / (u - d)
    j = np.arange(steps + 1)
    ST = S * u**j * d**(steps - j)
    conv = ratio * ST
    cpn = coupon * face * dt
    V = np.maximum(face + cpn, conv)
    E = np.where(conv >= face + cpn, V, 0.0)  # composante action
    store = None
    for i in range(steps - 1, -1, -1):
        Si = S * u**np.arange(i + 1) * d**(i - np.arange(i + 1))
        Ec = np.exp(-r * dt) * (p * E[1:] + (1 - p) * E[:-1])
        Dc = np.exp(-(r + credit_spread) * dt) * (p * (V - E)[1:] + (1 - p) * (V - E)[:-1]) + cpn
        H = Ec + Dc
        cv = ratio * Si
        Vn, En = H.copy(), Ec.copy()
        if put_price is not None:
            m = put_price > Vn; Vn[m] = put_price; En[m] = 0.0
        if call_price is not None:
            m = Vn > np.maximum(call_price, cv); Vn[m] = np.maximum(call_price, cv[m]); En[m] = np.where(cv[m] >= call_price, Vn[m], 0.0)
        m = cv > Vn; Vn[m] = cv[m]; En[m] = cv[m]
        V, E = Vn, En
        if i == 1:
            store = (V.copy(), Si.copy())
    floor = face * np.exp(-(r + credit_spread) * T) + sum(coupon * face * dt * np.exp(-(r + credit_spread) * k * dt) for k in range(1, steps + 1))
    delta = (store[0][1] - store[0][0]) / (store[1][1] - store[1][0]) / ratio
    parity = ratio * S
    return {"price": float(V[0]), "delta": float(delta), "bond_floor": float(floor), "parity": float(parity),
            "conversion_premium": float(V[0] / parity - 1)}


def cva_option(S, K, T, r, sigma, hazard, recovery=0.4, n_times=24, n_paths=20000, option="call", seed=0):
    """CVA d'une option OTC ACHETÉE à une contrepartie risquée (on est exposé : valeur > 0).
    CVA = (1 - R) somme_i EE(t_i) x DF(t_i) x PD(t_{i-1}, t_i),  PD = e^{-h t_{i-1}} - e^{-h t_i}.
    EE(t) : exposition attendue = espérance de la valeur de l'option en t (simulée)."""
    rng = np.random.default_rng(seed)
    times = np.linspace(T / n_times, T, n_times)
    z = rng.standard_normal((n_paths, n_times))
    dt = np.diff(np.r_[0, times])
    logS = np.log(S) + np.cumsum((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z, axis=1)
    ee = []
    for i, t in enumerate(times):
        St = np.exp(logS[:, i])
        val = bs_price(St, K, max(T - t, 1e-8), r, sigma, 0.0, option)
        ee.append(float(np.mean(val)))
    pd = np.exp(-hazard * np.r_[0, times[:-1]]) - np.exp(-hazard * times)
    cva = (1 - recovery) * sum(e * np.exp(-r * t) * p for e, t, p in zip(ee, times, pd))
    return {"cva": float(cva), "price_riskfree": float(bs_price(S, K, T, r, sigma, 0.0, option)), "EE": ee, "times": times}


def slv_leverage(S0, T, r, v0, kappa, theta, xi, rho, local_vol_fn, n_paths=20000, steps=50, n_bins=20, seed=0):
    """Vol stochastique locale : dS/S = L(S,t) sqrt(v) dW. Pour reproduire les vanilles,
    il faut L(S,t)^2 E[v | S_t = S] = sigma_loc(S,t)^2 (Gyöngy). Méthode des particules :
    on simule, on estime E[v | S] par classes de spot, on en déduit L. Renvoie la fonction
    de levier estimée à la date finale (grille de spots, L)."""
    rng = np.random.default_rng(seed)
    dt = T / steps
    S = np.full(n_paths, S0, float); v = np.full(n_paths, v0, float)
    grid = L = None
    for k in range(steps):
        t = k * dt
        qs = np.quantile(S, np.linspace(0, 1, n_bins + 1))
        idx = np.clip(np.searchsorted(qs, S) - 1, 0, n_bins - 1)
        Ev = np.array([v[idx == b].mean() if np.any(idx == b) else v.mean() for b in range(n_bins)])
        mids = 0.5 * (qs[1:] + qs[:-1])
        Lb = np.array([local_vol_fn(m, max(t, 1e-3)) for m in mids]) / np.sqrt(np.maximum(Ev, 1e-8))
        Lp = Lb[idx]
        z1 = rng.standard_normal(n_paths); z2 = rho * z1 + np.sqrt(1 - rho**2) * rng.standard_normal(n_paths)
        vp = np.maximum(v, 0)
        S = S * np.exp((r - 0.5 * Lp**2 * vp) * dt + Lp * np.sqrt(vp * dt) * z1)
        v = np.maximum(v + kappa * (theta - vp) * dt + xi * np.sqrt(vp * dt) * z2, 0)
        grid, L = mids, Lb
    return {"spots": grid, "leverage": L}


def skew_pnl_attribution(S, S_new, K, T, r, atm_vol, skew, dt_days=1, regime="sticky_strike", option="call"):
    """P&L d'une option quand le spot bouge, selon la dynamique du smile.
    vol(K) = atm_vol - skew x ln(K / S_ref) ; skew > 0 = pente négative (equity).
    - sticky strike : S_ref fixe -> la vol de CE strike ne change pas ;
    - sticky moneyness : S_ref = nouveau spot -> le smile glisse avec le spot."""
    vol0 = atm_vol - skew * np.log(K / S)
    ref = S if regime == "sticky_strike" else S_new
    vol1 = atm_vol - skew * np.log(K / ref)
    T1 = max(T - dt_days / 365, 1e-6)
    p0 = bs_price(S, K, T, r, vol0, 0.0, option)
    p1 = bs_price(S_new, K, T1, r, vol1, 0.0, option)
    g = G.greeks(S, K, T, r, vol0, 0.0, option)
    dS = S_new - S
    return {"pnl": float(p1 - p0), "delta_gamma": float(g["delta"] * dS + 0.5 * g["gamma"] * dS**2),
            "vega_from_smile": float(g["vega"] * (vol1 - vol0) * 100), "theta": float(g["theta"] * dt_days),
            "vol_before": float(vol0), "vol_after": float(vol1)}


def vv_hedge_weights(S, T, r, q, target, hedges):
    """Couverture vanna-volga d'un book : trouve les quantités de trois options de couverture
    (listes (K, sigma, type)) qui neutralisent le vega, la vanna et la volga de la cible
    (somme de grecques de la position `target` = dict vega, vanna, volga)."""
    M = np.array([[G.vega(S, K, T, r, s, q), G.vanna(S, K, T, r, s, q), G.volga(S, K, T, r, s, q)] for K, s, _ in hedges]).T
    b = -np.array([target["vega"], target["vanna"], target["volga"]])
    return np.linalg.solve(M, b)
