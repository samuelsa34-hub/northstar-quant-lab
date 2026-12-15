"""
rates.py — Options de taux : Bachelier, Black-76, caplets, caps, swaptions, options sur futures de taux.
=======================================================================================================

Pourquoi un module à part ? Sur les taux, le sous-jacent n'est pas une action :
- c'est un TAUX FORWARD (caplet) ou un TAUX DE SWAP FORWARD (swaption) ;
- il peut être négatif (2015-2022 en zone euro) : le modèle log-normal (Black)
  ne marche plus, on utilise le modèle NORMAL (Bachelier), vol cotée en points
  de base par an ("vol normale 80 bp") ;
- l'actualisation se fait avec le bon numéraire : facteur d'actualisation au
  paiement (caplet) ou ANNUITÉ du swap (swaption).

Notations
---------
F      : taux forward (ex. 0.025 = 2,5 %)              [décimal]
K      : strike en taux                                 [décimal]
T      : date de fixing / d'exercice                    [années]
sigma_n: vol normale (bachelier)                        [décimal/an, 0.008 = 80 bp]
sigma_b: vol log-normale (Black)                        [décimal/an, 0.30 = 30 %]
tau    : fraction d'année de la période d'intérêt       [années, 0.25 pour 3 mois]
DF     : facteur d'actualisation à la date de paiement  [sans unité]
A      : annuité = somme(tau_i x DF_i) du swap sous-jacent
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

__all__ = ["bachelier", "bachelier_greeks", "black_rate", "normal_from_black", "black_from_normal",
           "caplet", "cap", "swaption", "future_rate_option", "futures_style_option"]


def bachelier(F, K, T, sigma_n, df=1.0, option="call"):
    """Modèle normal : dF = sigma_n dW.

    Call (payer) = DF [ (F - K) N(d) + sigma_n sqrt(T) n(d) ],  d = (F - K) / (sigma_n sqrt T)
    Put (receiver) = DF [ (K - F) N(-d) + sigma_n sqrt(T) n(d) ]
    ATM : prix = DF x sigma_n x sqrt(T / 2 pi) ≈ 0,4 x sigma_n sqrt(T)  (pas de S devant !)
    """
    s = sigma_n * np.sqrt(T)
    d = (F - K) / s
    if option == "call":
        return df * ((F - K) * norm.cdf(d) + s * norm.pdf(d))
    return df * ((K - F) * norm.cdf(-d) + s * norm.pdf(d))


def bachelier_greeks(F, K, T, sigma_n, df=1.0, option="call"):
    """Delta (par unité de F), gamma, vega (par 1 bp de vol normale)."""
    s = sigma_n * np.sqrt(T)
    d = (F - K) / s
    delta = df * (norm.cdf(d) if option == "call" else norm.cdf(d) - 1)
    return {"price": bachelier(F, K, T, sigma_n, df, option), "delta": delta,
            "gamma": df * norm.pdf(d) / s, "vega_bp": df * np.sqrt(T) * norm.pdf(d) * 1e-4}


def black_rate(F, K, T, sigma_b, df=1.0, option="call"):
    """Black-76 sur un taux (F et K > 0 obligatoires)."""
    if F <= 0 or K <= 0:
        raise ValueError("Black log-normal impossible avec un taux ou un strike <= 0 : utiliser Bachelier")
    v = sigma_b * np.sqrt(T)
    d1 = (np.log(F / K) + 0.5 * v * v) / v
    d2 = d1 - v
    if option == "call":
        return df * (F * norm.cdf(d1) - K * norm.cdf(d2))
    return df * (K * norm.cdf(-d2) - F * norm.cdf(-d1))


def normal_from_black(F, K, T, sigma_b):
    """Vol normale équivalente (même prix). Approximation ATM : sigma_n ≈ sigma_b x F."""
    target = black_rate(F, K, T, sigma_b)
    return brentq(lambda s: bachelier(F, K, T, s) - target, 1e-7, 1.0)


def black_from_normal(F, K, T, sigma_n):
    target = bachelier(F, K, T, sigma_n)
    return brentq(lambda s: black_rate(F, K, T, s) - target, 1e-5, 10.0)


def caplet(F, K, T, tau, df_pay, vol, notional=1.0, model="normal", option="cap"):
    """Caplet (call sur taux) ou floorlet (put) : paie N tau max(L - K, 0) en T + tau.

    Valeur = N x tau x DF(T+tau) x prix_modèle(F, K, T, vol).
    """
    opt = "call" if option == "cap" else "put"
    f = bachelier if model == "normal" else black_rate
    return notional * tau * f(F, K, T, vol, df_pay, opt)


def cap(forwards, K, fix_times, taus, dfs_pay, vol, notional=1.0, model="normal", option="cap"):
    """Cap = somme de caplets (vol plate). Renvoie (prix, liste des caplets)."""
    caplets = [caplet(F, K, T, t, d, vol, notional, model, option) for F, T, t, d in zip(forwards, fix_times, taus, dfs_pay)]
    return float(sum(caplets)), caplets


def swaption(F_swap, K, T, annuity, vol, notional=1.0, model="normal", payer=True):
    """Swaption européenne : droit d'entrer en T dans un swap payeur (receveur) au taux K.

    Payoff en T : A(T) x max(S - K, 0)  ->  prix = N x A(0) x modèle(F_swap, K, T, vol).
    L'annuité A joue le rôle du facteur d'actualisation : c'est le numéraire naturel.
    """
    opt = "call" if payer else "put"
    f = bachelier if model == "normal" else black_rate
    return notional * f(F_swap, K, T, vol, annuity, opt)


def future_rate_option(fut_price, K_price, T, sigma_n_rate, option="call", tick_value=25.0, tick=0.005):
    """Option sur future de taux court (SOFR 3M, Euribor 3M) : prix du future = 100 - taux.

    Un CALL sur le future = un PUT (floor) sur le taux : il gagne si les taux BAISSENT.
    On price en normal sur le taux : F_rate = 100 - fut_price, K_rate = 100 - K_price.
    Retourne le prix en points de future et en devise par contrat.
    """
    F_rate, K_rate = 100 - fut_price, 100 - K_price
    rate_opt = "put" if option == "call" else "call"
    pts = bachelier(F_rate, K_rate, T, sigma_n_rate * 100, 1.0, rate_opt)  # en points (1 point = 1 %)
    return {"points": float(pts), "ticks": float(pts / tick), "value": float(pts / tick * tick_value)}


def futures_style_option(F, K, T, sigma, option="call"):
    """Option à prime "futures-style" (ex. options Eurex sur futures Bund) : pas de prime
    payée d'avance, la position est marquée au marché chaque jour (appels de marge).
    => pas d'actualisation (df = 1) et l'exercice anticipé d'une américaine n'apporte
    jamais rien : américaine = européenne non actualisée.
    """
    v = sigma * np.sqrt(T)
    d1 = (np.log(F / K) + 0.5 * v * v) / v
    d2 = d1 - v
    if option == "call":
        return F * norm.cdf(d1) - K * norm.cdf(d2)
    return K * norm.cdf(-d2) - F * norm.cdf(-d1)
