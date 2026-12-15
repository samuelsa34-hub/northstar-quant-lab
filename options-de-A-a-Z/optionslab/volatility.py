"""
volatility.py — Mesurer, prévoir et modéliser la volatilité.
============================================================

Trois notions à ne JAMAIS confondre :
1. Vol réalisée (historique) : ce que le marché a FAIT (écart-type des rendements).
2. Vol implicite : ce que le marché PRICE (inversion de BS sur un prix d'option).
3. Vol future réalisée : ce qui VA se passer — c'est elle qui décide du P&L
   d'un delta-hedger (module 09).
Le métier de trader d'options = parier sur l'écart entre 2 et 3.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from .black_scholes import bs_price

__all__ = ["close_to_close", "parkinson", "garman_klass", "rogers_satchell", "yang_zhang",
           "ewma_vol", "garch11_fit", "garch11_forecast", "svi_raw", "svi_fit",
           "svi_butterfly_density", "breeden_litzenberger", "atm_vol_term_structure"]

TRADING_DAYS = 252


def close_to_close(close, ann=TRADING_DAYS):
    """sigma = sqrt(ann) * std( ln(C_t / C_{t-1}) ). Estimateur de référence.

    Pourquoi sqrt(252) ? Si les rendements quotidiens sont indépendants, les
    variances s'additionnent : Var(annuel) = 252 Var(jour) => vol x sqrt(252).
    Règle de tête : vol quotidienne ~ vol annuelle / 16 (car sqrt(256) = 16).
    """
    lr = np.diff(np.log(np.asarray(close, float)))
    return float(np.std(lr, ddof=1) * np.sqrt(ann))


def parkinson(high, low, ann=TRADING_DAYS):
    """Parkinson (1980) : utilise le range haut-bas. ~5x plus efficace que close-close."""
    hl = np.log(np.asarray(high) / np.asarray(low))
    return float(np.sqrt(ann * np.mean(hl**2) / (4 * np.log(2))))


def garman_klass(open_, high, low, close, ann=TRADING_DAYS):
    """Garman-Klass (1980) : OHLC, suppose drift nul et pas de saut d'ouverture."""
    hl = np.log(np.asarray(high) / np.asarray(low))
    co = np.log(np.asarray(close) / np.asarray(open_))
    return float(np.sqrt(ann * np.mean(0.5 * hl**2 - (2 * np.log(2) - 1) * co**2)))


def rogers_satchell(open_, high, low, close, ann=TRADING_DAYS):
    """Rogers-Satchell (1991) : robuste à un drift non nul."""
    o, h, l, c = map(lambda x: np.log(np.asarray(x, float)), (open_, high, low, close))
    rs = (h - c) * (h - o) + (l - c) * (l - o)
    return float(np.sqrt(ann * np.mean(rs)))


def yang_zhang(open_, high, low, close, ann=TRADING_DAYS):
    """Yang-Zhang (2000) : combine overnight, open-close et Rogers-Satchell (gère les gaps)."""
    o, h, l, c = map(lambda x: np.log(np.asarray(x, float)), (open_, high, low, close))
    overnight = o[1:] - c[:-1]
    oc = c[1:] - o[1:]
    rs = (h[1:] - c[1:]) * (h[1:] - o[1:]) + (l[1:] - c[1:]) * (l[1:] - o[1:])
    n = len(oc)
    k = 0.34 / (1.34 + (n + 1) / (n - 1))
    var = np.var(overnight, ddof=1) + k * np.var(oc, ddof=1) + (1 - k) * np.mean(rs)
    return float(np.sqrt(ann * var))


def ewma_vol(returns, lam=0.94, ann=TRADING_DAYS):
    """EWMA (RiskMetrics) : sigma_t^2 = lam sigma_{t-1}^2 + (1 - lam) r_{t-1}^2.

    lam = 0.94 : demi-vie ~ 11 jours. Réagit vite aux chocs, sans retour à la moyenne.
    """
    r = np.asarray(returns, float)
    var = np.empty_like(r)
    var[0] = r[:20].var() if len(r) > 20 else r.var()
    for t in range(1, len(r)):
        var[t] = lam * var[t - 1] + (1 - lam) * r[t - 1] ** 2
    return np.sqrt(var * ann)


def garch11_fit(returns):
    """GARCH(1,1) par maximum de vraisemblance gaussienne.

    sigma_t^2 = omega + alpha r_{t-1}^2 + beta sigma_{t-1}^2
    - alpha : réaction aux chocs ; beta : persistance ; alpha + beta < 1.
    - variance de long terme V_L = omega / (1 - alpha - beta)  -> retour à la moyenne.
    """
    r = np.asarray(returns, float) - np.mean(returns)
    v0 = r.var()

    def nll(p):
        w, a, b = p
        if w <= 0 or a < 0 or b < 0 or a + b >= 0.9999:
            return 1e10
        var = np.empty_like(r); var[0] = v0
        for t in range(1, len(r)):
            var[t] = w + a * r[t - 1] ** 2 + b * var[t - 1]
        return 0.5 * np.sum(np.log(var) + r**2 / var)

    res = minimize(nll, x0=[v0 * 0.05, 0.08, 0.9], method="Nelder-Mead",
                   options={"maxiter": 4000, "xatol": 1e-10, "fatol": 1e-10})
    w, a, b = res.x
    return {"omega": w, "alpha": a, "beta": b, "long_run_vol": float(np.sqrt(w / (1 - a - b) * TRADING_DAYS)),
            "persistence": a + b, "half_life_days": float(np.log(0.5) / np.log(a + b))}


def garch11_forecast(params, current_var_daily, horizon_days):
    """Vol moyenne prévue sur l'horizon (annualisée) : la term structure GARCH.

    E[sigma_{t+k}^2] = V_L + (a+b)^k (sigma_t^2 - V_L)
    Cela explique pourquoi la term structure de vol implicite converge vers un
    niveau de long terme.
    """
    w, a, b = params["omega"], params["alpha"], params["beta"]
    VL = w / (1 - a - b)
    k = np.arange(horizon_days)
    path = VL + (a + b) ** k * (current_var_daily - VL)
    return float(np.sqrt(path.mean() * TRADING_DAYS))


def svi_raw(k, a, b, rho, m, s):
    """SVI 'raw' (Gatheral 2004) : variance totale implicite w(k) = sigma^2 T

    w(k) = a + b [ rho (k - m) + sqrt((k - m)^2 + s^2) ],   k = ln(K / F)
    a : niveau ; b : pente des ailes ; rho : asymétrie (skew) ; m : translation ;
    s : courbure ATM. Asymptotes linéaires => cohérent avec la formule des
    moments de Lee (les ailes de la variance croissent au plus linéairement en k).
    """
    k = np.asarray(k, float)
    return a + b * (rho * (k - m) + np.sqrt((k - m) ** 2 + s**2))


def svi_fit(k, total_var, w_weights=None):
    """Calibration SVI par moindres carrés sur la variance totale."""
    k, wv = np.asarray(k, float), np.asarray(total_var, float)
    wts = np.ones_like(k) if w_weights is None else np.asarray(w_weights)

    def obj(p):
        a, b, rho, m, s = p
        if b < 0 or abs(rho) >= 1 or s <= 0 or a + b * s * np.sqrt(1 - rho**2) < 0:
            return 1e6
        return np.sum(wts * (svi_raw(k, *p) - wv) ** 2)

    x0 = [wv.min() * 0.5, 0.1, -0.5, 0.0, 0.1]
    res = minimize(obj, x0, method="Nelder-Mead", options={"maxiter": 20000, "xatol": 1e-12, "fatol": 1e-14})
    return dict(zip(["a", "b", "rho", "m", "s"], res.x))


def svi_butterfly_density(k, a, b, rho, m, s):
    """Fonction g(k) de Gatheral : g(k) >= 0 partout <=> pas d'arbitrage papillon.

    g(k) = (1 - k w'/(2w))^2 - (w')^2/4 (1/w + 1/4) + w''/2
    (g est, à un facteur près, la densité risque-neutre implicite.)
    """
    k = np.asarray(k, float)
    x = k - m
    sq = np.sqrt(x**2 + s**2)
    w = a + b * (rho * x + sq)
    w1 = b * (rho + x / sq)
    w2 = b * s**2 / sq**3
    return (1 - k * w1 / (2 * w)) ** 2 - w1**2 / 4 * (1 / w + 0.25) + w2 / 2


def breeden_litzenberger(strikes, call_prices, r, T):
    """Densité risque-neutre q(K) = e^{rT} d2C/dK2 (Breeden-Litzenberger 1978).

    Intuition : un papillon serré centré en K, de largeur dK, normalisé par dK^2,
    paie ~ un Dirac en K. Son prix = probabilité (actualisée) de finir en K.
    """
    K = np.asarray(strikes, float); C = np.asarray(call_prices, float)
    d2 = (C[2:] - 2 * C[1:-1] + C[:-2]) / ((K[2:] - K[:-2]) / 2) ** 2
    return K[1:-1], np.exp(r * T) * d2


def atm_vol_term_structure(maturities, total_variances):
    """Vols forward entre maturités : sigma_fwd^2 (T2 - T1) = w(T2) - w(T1).

    Si w(T) décroît, la vol forward serait imaginaire => arbitrage calendaire.
    """
    T = np.asarray(maturities, float); w = np.asarray(total_variances, float)
    dw = np.diff(w); dT = np.diff(T)
    if np.any(dw < 0):
        raise ValueError("Variance totale décroissante : arbitrage calendaire !")
    return np.sqrt(dw / dT)
