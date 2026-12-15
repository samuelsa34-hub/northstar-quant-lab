"""
models.py — Au-delà de Black-Scholes : modèles qui produisent un smile.
======================================================================

- Merton (1976) : diffusion + sauts -> smile court terme prononcé.
- Heston (1993) : volatilité stochastique (variance CIR corrélée au spot) ->
  skew via rho < 0, smile via vol-of-vol.
- SABR (Hagan et al. 2002) : standard des desks taux, formule d'approximation
  de la vol implicite.
- Dupire (1994) : vol locale sigma(K, T) extraite de la surface implicite :
  le SEUL modèle de diffusion à une dimension qui reprice tous les vanilles.
"""
from __future__ import annotations

from math import factorial

import numpy as np
from scipy.integrate import quad

from .black_scholes import bs_price

__all__ = ["merton_jump_price", "heston_price", "sabr_implied_vol", "dupire_local_vol"]


def merton_jump_price(S, K, T, r, sigma, lam, mu_j, sigma_j, q=0.0, option="call", n_terms=60):
    """Merton : somme de prix BS pondérés par la loi de Poisson du nombre de sauts.

    lam : intensité (sauts/an) ; saut log-normal ln(1+J) ~ N(mu_j, sigma_j^2).
    k = E[J] = e^{mu_j + sigma_j^2/2} - 1 ; lam' = lam (1 + k).
    Prix = sum_n e^{-lam' T} (lam' T)^n / n! x BS(S, K, T, r_n, sigma_n)
       r_n = r - lam k + n ln(1+k)/T ; sigma_n^2 = sigma^2 + n sigma_j^2 / T
    """
    k = np.exp(mu_j + 0.5 * sigma_j**2) - 1
    lp = lam * (1 + k)
    total = 0.0
    for n in range(n_terms):
        rn = r - lam * k + n * np.log(1 + k) / T
        sn = np.sqrt(sigma**2 + n * sigma_j**2 / T)
        w = np.exp(-lp * T) * (lp * T) ** n / factorial(n)
        total += w * bs_price(S, K, T, rn, sn, q, option)
    return float(total)


def heston_price(S, K, T, r, v0, kappa, theta, xi, rho, q=0.0, option="call"):
    """Heston par transformée de Fourier (forme "little trap" d'Albrecher et al.).

    dS = (r - q) S dt + sqrt(v) S dW1
    dv = kappa (theta - v) dt + xi sqrt(v) dW2,   d<W1,W2> = rho dt
    v0 : variance initiale ; theta : variance long terme ; kappa : vitesse de retour ;
    xi : vol de la variance ("vol of vol") ; rho : corrélation spot/vol (< 0 en equity).
    Condition de Feller 2 kappa theta > xi^2 : la variance ne touche pas 0.
    """
    def cf(u, j):
        b = kappa - rho * xi if j == 1 else kappa
        uj = 0.5 if j == 1 else -0.5
        d = np.sqrt((rho * xi * 1j * u - b) ** 2 - xi**2 * (2 * uj * 1j * u - u**2))
        g = (b - rho * xi * 1j * u - d) / (b - rho * xi * 1j * u + d)
        C = (r - q) * 1j * u * T + kappa * theta / xi**2 * (
            (b - rho * xi * 1j * u - d) * T - 2 * np.log((1 - g * np.exp(-d * T)) / (1 - g)))
        D = (b - rho * xi * 1j * u - d) / xi**2 * (1 - np.exp(-d * T)) / (1 - g * np.exp(-d * T))
        return np.exp(C + D * v0 + 1j * u * np.log(S))

    def Pj(j):
        f = lambda u: (np.exp(-1j * u * np.log(K)) * cf(u, j) / (1j * u)).real
        return 0.5 + quad(f, 1e-8, 200, limit=400)[0] / np.pi

    call = S * np.exp(-q * T) * Pj(1) - K * np.exp(-r * T) * Pj(2)
    if option == "call":
        return float(call)
    return float(call - S * np.exp(-q * T) + K * np.exp(-r * T))


def sabr_implied_vol(F, K, T, alpha, beta, rho, nu):
    """Formule de Hagan (2002) : vol implicite log-normale du modèle SABR.

    dF = sigma F^beta dW1 ; dsigma = nu sigma dW2 ; d<W1,W2> = rho dt
    alpha : niveau de vol ; beta : élasticité (0 normal, 1 lognormal) ;
    rho : pente (skew) ; nu : vol de vol (courbure du smile).
    """
    if abs(F - K) < 1e-12:
        Fb = F ** (1 - beta)
        return alpha / Fb * (1 + ((1 - beta) ** 2 / 24 * alpha**2 / Fb**2
                                  + rho * beta * nu * alpha / (4 * Fb) + (2 - 3 * rho**2) / 24 * nu**2) * T)
    logFK = np.log(F / K)
    FKb = (F * K) ** ((1 - beta) / 2)
    z = nu / alpha * FKb * logFK
    x = np.log((np.sqrt(1 - 2 * rho * z + z**2) + z - rho) / (1 - rho))
    pre = alpha / (FKb * (1 + (1 - beta) ** 2 / 24 * logFK**2 + (1 - beta) ** 4 / 1920 * logFK**4))
    corr = 1 + ((1 - beta) ** 2 / 24 * alpha**2 / FKb**2 + rho * beta * nu * alpha / (4 * FKb)
                + (2 - 3 * rho**2) / 24 * nu**2) * T
    return float(pre * z / x * corr)


def dupire_local_vol(S, r, q, implied_vol_fn, K, T, dK=None, dT=1e-3):
    """Vol locale de Dupire à partir d'une surface de vol implicite sigma_imp(K, T).

    sigma_loc^2(K,T) = [dC/dT + (r - q) K dC/dK + q C] / [1/2 K^2 d2C/dK2]
    Le dénominateur est la densité (Breeden-Litzenberger) : si elle est
    négative, la surface contient un arbitrage papillon.
    """
    dK = dK or 0.01 * K
    C = lambda k, t: bs_price(S, k, t, r, implied_vol_fn(k, t), q, "call")
    c0 = C(K, T)
    dCdT = (C(K, T + dT) - C(K, T - dT)) / (2 * dT)
    dCdK = (C(K + dK, T) - C(K - dK, T)) / (2 * dK)
    d2CdK2 = (C(K + dK, T) - 2 * c0 + C(K - dK, T)) / dK**2
    num = dCdT + (r - q) * K * dCdK + q * c0
    den = 0.5 * K**2 * d2CdK2
    return float(np.sqrt(max(num / den, 0.0)))
