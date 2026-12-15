"""
monte_carlo.py — Pricing par simulation de Monte-Carlo.
=======================================================

Idée : sous la probabilité risque-neutre Q,
        V_0 = e^{-rT} E_Q[ payoff ]
On simule M trajectoires du sous-jacent, on calcule le payoff de chacune, on
moyenne et on actualise. Loi des grands nombres => convergence ;
TCL => erreur standard = écart-type(payoff) / sqrt(M) : pour diviser l'erreur
par 10, il faut 100 fois plus de trajectoires.

Simulation exacte du GBM (pas d'erreur de discrétisation) :
    S_{t+dt} = S_t exp( (r - q - sigma^2/2) dt + sigma sqrt(dt) Z ),  Z ~ N(0,1)
Le terme -sigma^2/2 (correction d'Itô) assure E[S_T] = S_0 e^{(r-q)T}.

Réduction de variance incluses :
- variables antithétiques : on utilise Z et -Z
- variable de contrôle : on corrige avec un produit dont on connaît le prix exact
Longstaff-Schwartz (LSM) : options américaines par régression.
"""
from __future__ import annotations

import numpy as np

from .black_scholes import bs_price

__all__ = ["gbm_paths", "mc_european", "mc_asian_arithmetic", "geometric_asian_price",
           "lsm_american", "correlated_gbm_paths"]


def gbm_paths(S0, T, r, sigma, q=0.0, steps=252, n_paths=10000, antithetic=True, seed=None):
    """Matrice (n_paths, steps+1) de trajectoires GBM risque-neutres."""
    rng = np.random.default_rng(seed)
    dt = T / steps
    half = n_paths // 2 if antithetic else n_paths
    Z = rng.standard_normal((half, steps))
    if antithetic:
        Z = np.vstack([Z, -Z])
    incr = (r - q - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z
    logS = np.log(S0) + np.cumsum(incr, axis=1)
    return np.hstack([np.full((Z.shape[0], 1), S0), np.exp(logS)])


def correlated_gbm_paths(S0, T, r, sigmas, corr, q=None, steps=252, n_paths=10000, seed=None):
    """Trajectoires multi-actifs corrélées via la décomposition de Cholesky.

    Si L L^T = corr, alors L Z (Z iid N(0,1)) a la matrice de corrélation corr.
    Indispensable pour basket, worst-of, best-of, autocall multi-sous-jacents.
    Retour : tableau (n_assets, n_paths, steps+1).
    """
    rng = np.random.default_rng(seed)
    S0, sig = np.asarray(S0, float), np.asarray(sigmas, float)
    q = np.zeros_like(S0) if q is None else np.asarray(q, float)
    L = np.linalg.cholesky(np.asarray(corr, float))
    dt = T / steps
    Z = rng.standard_normal((len(S0), n_paths, steps))
    Zc = np.einsum("ij,jkl->ikl", L, Z)
    drift = ((r - q - 0.5 * sig**2) * dt)[:, None, None]
    incr = drift + (sig * np.sqrt(dt))[:, None, None] * Zc
    logS = np.log(S0)[:, None, None] + np.cumsum(incr, axis=2)
    out = np.concatenate([np.repeat(S0[:, None, None], n_paths, axis=1), np.exp(logS)], axis=2)
    return out


def mc_european(S0, K, T, r, sigma, q=0.0, n_paths=200000, option="call", control_variate=True, seed=0):
    """Call/put européen par MC (un seul pas suffit : le payoff ne dépend que de S_T).

    Variable de contrôle : S_T lui-même, dont l'espérance est connue (S0 e^{(r-q)T}).
    Retourne (prix, erreur standard).
    """
    rng = np.random.default_rng(seed)
    Z = rng.standard_normal(n_paths // 2)
    Z = np.concatenate([Z, -Z])
    ST = S0 * np.exp((r - q - 0.5 * sigma**2) * T + sigma * np.sqrt(T) * Z)
    pay = np.maximum(ST - K, 0) if option == "call" else np.maximum(K - ST, 0)
    disc = np.exp(-r * T)
    X = disc * pay
    if control_variate:
        Y = disc * ST
        EY = S0 * np.exp(-q * T)
        c = np.cov(X, Y)
        b = c[0, 1] / c[1, 1]
        X = X - b * (Y - EY)
    return float(X.mean()), float(X.std(ddof=1) / np.sqrt(len(X)))


def geometric_asian_price(S0, K, T, r, sigma, q=0.0, n_fix=252, option="call"):
    """Formule fermée de l'asiatique à moyenne GÉOMÉTRIQUE discrète (Kemna-Vorst).

    La moyenne géométrique de log-normales est log-normale : on retombe sur un
    BSM avec une vol et un drift ajustés. Sert de variable de contrôle pour
    l'asiatique arithmétique (très corrélée).
    """
    nn = n_fix
    sig_a = sigma * np.sqrt((nn + 1) * (2 * nn + 1) / (6 * nn**2))
    mu = (r - q - 0.5 * sigma**2) * (nn + 1) / (2 * nn) + 0.5 * sig_a**2
    # Forward de la moyenne géométrique : S0 e^{mu T}; on price avec q_eff = r - mu
    return bs_price(S0, K, T, r, sig_a, q=r - mu, option=option)


def mc_asian_arithmetic(S0, K, T, r, sigma, q=0.0, n_fix=252, n_paths=50000, option="call", seed=0):
    """Asiatique arithmétique (moyenne sur n_fix dates équidistantes) + contrôle géométrique."""
    paths = gbm_paths(S0, T, r, sigma, q, n_fix, n_paths, True, seed)[:, 1:]
    arith = paths.mean(axis=1)
    geo = np.exp(np.log(paths).mean(axis=1))
    sign = 1 if option == "call" else -1
    disc = np.exp(-r * T)
    X = disc * np.maximum(sign * (arith - K), 0)
    Y = disc * np.maximum(sign * (geo - K), 0)
    EY = geometric_asian_price(S0, K, T, r, sigma, q, n_fix, option)
    c = np.cov(X, Y)
    b = c[0, 1] / c[1, 1]
    Xc = X - b * (Y - EY)
    return float(Xc.mean()), float(Xc.std(ddof=1) / np.sqrt(n_paths))


def lsm_american(S0, K, T, r, sigma, q=0.0, steps=50, n_paths=50000, option="put", seed=0, degree=3):
    """Longstaff-Schwartz (2001) : option américaine par Monte-Carlo.

    À chaque date, pour les chemins dans la monnaie, on régresse la valeur de
    continuation actualisée sur des polynômes du spot. On exerce si la valeur
    d'exercice > continuation estimée. Méthode reine pour les américaines
    multi-sous-jacents ou path-dependent (où les arbres explosent).
    """
    paths = gbm_paths(S0, T, r, sigma, q, steps, n_paths, True, seed)
    dt = T / steps
    disc = np.exp(-r * dt)
    sign = 1 if option == "call" else -1
    cash = np.maximum(sign * (paths[:, -1] - K), 0)
    for t in range(steps - 1, 0, -1):
        cash *= disc
        St = paths[:, t]
        ex = np.maximum(sign * (St - K), 0)
        itm = ex > 0
        if itm.sum() > degree + 1:
            x = St[itm] / K
            A = np.vander(x, degree + 1)
            coef, *_ = np.linalg.lstsq(A, cash[itm], rcond=None)
            cont = A @ coef
            exercise = ex[itm] > cont
            idx = np.where(itm)[0][exercise]
            cash[idx] = ex[idx]
    price = disc * cash.mean()
    return float(max(price, max(sign * (S0 - K), 0)))
