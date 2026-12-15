"""
backtest.py — Backtester des stratégies d'options systématiques.
================================================================

Deux sources de données :
1. un MARCHÉ SIMULÉ réaliste (vol stochastique + sauts + prime de risque de vol),
   utile pour apprendre sans données ;
2. tes DONNÉES RÉELLES : un CSV de clôtures quotidiennes (colonnes date, close, et
   optionnellement iv = vol implicite ATM en %, ex. VIX ou VSTOXX). Sans colonne iv,
   la vol implicite est approchée par la vol réalisée des 21 derniers jours + une
   prime de risque de vol (paramètre vrp) — c'est une APPROXIMATION, indiquée comme telle.

Stratégies (roulées tous les `roll` jours, options pricées en Black-Scholes avec la vol
implicite du jour et un skew linéaire en moneyness) :
- buy_hold      : l'indice seul ;
- putwrite      : vente de put ATM garantie par du cash (type indice PUT de Cboe) ;
- buywrite      : indice + vente de call ATM (type BXM) ;
- protective    : indice + achat de put 5 % OTM (type PPUT) ;
- collar        : indice + put 95 % acheté + call 105 % vendu ;
- short_strangle: vente de strangle 90/110 garantie par du cash.
Coûts : spread bid/ask exprimé en points de vol.
"""
from __future__ import annotations

import csv

import numpy as np

from .black_scholes import bs_price

__all__ = ["simulate_market", "load_csv", "run_backtest", "metrics", "multi_seed_summary", "STRATEGIES"]


def simulate_market(n_days=252 * 15, S0=100.0, mu=0.07, v_long=0.15, kappa=3.0, xi=0.6, rho=-0.7,
                    jump_lambda=0.3, jump_mean=-0.05, jump_std=0.04, vrp=0.035, seed=1):
    """Marché simulé : Heston discret + sauts de Merton (drift compensé : rendement espéré = mu).
    Vol implicite = vol totale attendue (diffusion + sauts) + vrp : la vol implicite est en
    moyenne AU-DESSUS de la réalisée, comme observé sur les indices actions."""
    kj = np.exp(jump_mean + 0.5 * jump_std**2) - 1
    jump_var = jump_lambda * (jump_mean**2 + jump_std**2)
    rng = np.random.default_rng(seed)
    dt = 1 / 252
    S = np.empty(n_days + 1); v = np.empty(n_days + 1); iv = np.empty(n_days + 1)
    S[0], v[0] = S0, v_long**2
    for t in range(n_days):
        z1 = rng.standard_normal(); z2 = rho * z1 + np.sqrt(1 - rho**2) * rng.standard_normal()
        vp = max(v[t], 1e-6)
        jump = 0.0
        if rng.random() < jump_lambda * dt:
            jump = jump_mean + jump_std * rng.standard_normal()
            v[t] = vp = vp + 0.04  # un krach fait bondir la vol
        S[t + 1] = S[t] * np.exp((mu - jump_lambda * kj - 0.5 * vp) * dt + np.sqrt(vp * dt) * z1 + jump)
        v[t + 1] = max(vp + kappa * (v_long**2 - vp) * dt + xi * np.sqrt(vp * dt) * z2, 1e-6)
        iv[t] = np.sqrt(vp + jump_var) + vrp
    iv[-1] = np.sqrt(v[-1] + jump_var) + vrp
    return {"close": S, "iv": iv, "source": "simulé"}


def load_csv(path, iv_col="iv", vrp=0.03):
    """Charge un CSV (date, close[, iv en %]). Sans iv : vol réalisée 21 j + vrp (approximation)."""
    closes, ivs = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row = {k.strip().lower(): v for k, v in row.items()}
            closes.append(float(row["close"]))
            ivs.append(float(row[iv_col]) / 100 if iv_col in row and row[iv_col] else np.nan)
    S = np.array(closes); iv = np.array(ivs)
    if np.isnan(iv).all():
        lr = np.diff(np.log(S), prepend=np.log(S[0]))
        rv = np.array([lr[max(1, i - 21):i + 1].std() * np.sqrt(252) if i > 5 else 0.18 for i in range(len(S))])
        iv = rv + vrp
        src = f"CSV, vol implicite approchée (réalisée 21 j + {vrp:.0%})"
    else:
        iv = np.where(np.isnan(iv), np.nanmean(iv), iv)
        src = "CSV, vol implicite fournie"
    return {"close": S, "iv": iv, "source": src}


def _skew_vol(iv, K, S, skew):
    """Skew linéaire : vol(K) = iv - skew x ln(K/S) (skew > 0 : puts plus chers)."""
    return max(iv - skew * np.log(K / S), 0.02)


STRATEGIES = {
    "buy_hold": "Indice seul",
    "putwrite": "Vente de put ATM garantie (type PUT)",
    "buywrite": "Covered call ATM (type BXM)",
    "protective": "Indice + put 95 % acheté (type PPUT)",
    "collar": "Indice + put 95 % / call 105 % (collar)",
    "short_strangle": "Vente de strangle 90/110 garantie",
}


def run_backtest(market, strategy="putwrite", roll=21, r=0.02, skew=0.15, spread_vol=0.005):
    """Simule la stratégie ; renvoie la courbe de valeur (base 100) et les primes encaissées/payées."""
    S, IV = market["close"], market["iv"]
    n = len(S) - 1
    T = roll / 252
    nav = np.empty(n + 1); nav[0] = 100.0
    legs, units, cash = [], 0.0, 100.0
    prem_log = []
    if strategy == "buy_hold":
        return {"nav": 100 * S / S[0], "premiums": []}
    for t in range(n + 1):
        if t % roll == 0 and t < n:  # échéance + nouvelle position
            # clôture des anciennes options à leur valeur intrinsèque (échéance)
            for kind, K, q in legs:
                cash += q * (max(S[t] - K, 0) if kind == "call" else max(K - S[t], 0))
            legs = []
            value = cash + units * S[t]
            stock = strategy in ("buywrite", "protective", "collar")
            units = value / S[t] if stock else 0.0
            cash = value - units * S[t]
            n_opt = value / S[t]
            if strategy == "putwrite":
                legs = [("put", S[t], -n_opt)]
            elif strategy == "buywrite":
                legs = [("call", S[t], -units)]
            elif strategy == "protective":
                legs = [("put", 0.95 * S[t], units)]
            elif strategy == "collar":
                legs = [("put", 0.95 * S[t], units), ("call", 1.05 * S[t], -units)]
            elif strategy == "short_strangle":
                legs = [("put", 0.9 * S[t], -n_opt), ("call", 1.1 * S[t], -n_opt)]
            for kind, K, q in legs:
                vol = _skew_vol(IV[t], K, S[t], skew) + (spread_vol if q > 0 else -spread_vol) * 0.5
                px = bs_price(S[t], K, T, r, vol, 0.0, kind)
                cash -= q * px
                prem_log.append(-q * px / value * 100)
        cash *= np.exp(r / 252)
        tau = max(T - (t % roll) / 252, 1e-6)
        mtm = sum(q * bs_price(S[t], K, tau, r, _skew_vol(IV[t], K, S[t], skew), 0.0, kind) for kind, K, q in legs)
        nav[t] = cash + units * S[t] + mtm
    return {"nav": nav, "premiums": prem_log}


def multi_seed_summary(strategies=None, n_seeds=20, **kw):
    """Moyenne des métriques sur plusieurs marchés simulés (un seul chemin ne prouve rien)."""
    strategies = strategies or list(STRATEGIES)
    out = {s: [] for s in strategies}
    for seed in range(n_seeds):
        mkt = simulate_market(seed=seed, **kw)
        for s in strategies:
            out[s].append(metrics(run_backtest(mkt, s)["nav"]))
    return {s: {k: float(np.mean([m[k] for m in v])) for k in v[0]} for s, v in out.items()}


def metrics(nav, periods=252):
    nav = np.asarray(nav, float)
    rets = np.diff(np.log(nav))
    years = len(rets) / periods
    cagr = (nav[-1] / nav[0]) ** (1 / years) - 1
    vol = rets.std() * np.sqrt(periods)
    peak = np.maximum.accumulate(nav)
    mdd = (nav / peak - 1).min()
    m = rets.mean(); sd = rets.std()
    skew = float(((rets - m) ** 3).mean() / sd**3) if sd > 0 else 0.0
    return {"CAGR": float(cagr), "vol": float(vol), "sharpe_0": float(cagr / vol) if vol > 0 else np.nan,
            "max_drawdown": float(mdd), "skew_daily": skew, "worst_day": float(rets.min())}
