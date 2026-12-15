"""
black_scholes.py — Le modèle de Black-Scholes-Merton (BSM) et ses cousins.
==========================================================================

Ce module est le cœur du cours. Chaque fonction est commentée pour que tu
comprennes *pourquoi* la formule a cette forme, pas seulement *comment*
l'appliquer.

Notations (les mêmes dans tout le repo)
---------------------------------------
S      : prix spot du sous-jacent aujourd'hui                     [devise, ex. EUR]
K      : prix d'exercice (strike)                                 [devise]
T      : maturité résiduelle                                      [années, ex. 0.5 = 6 mois]
r      : taux sans risque continu                                 [décimal/an, ex. 0.03 = 3 %]
q      : rendement de dividende continu (ou taux étranger en FX)  [décimal/an]
sigma  : volatilité implicite annualisée                          [décimal/an, ex. 0.20 = 20 %]
F      : prix forward = S * exp((r - q) * T)                      [devise]

Hypothèses de BSM (et ce qu'elles impliquent sur un desk)
---------------------------------------------------------
1. Le sous-jacent suit un mouvement brownien géométrique :
       dS = (mu - q) S dt + sigma S dW
   -> les log-rendements sont normaux, les prix log-normaux (jamais négatifs).
2. sigma et r sont constants          -> faux en pratique : d'où le smile (module 07).
3. Pas de coûts de transaction, trading continu, vente à découvert autorisée
   -> le delta-hedge parfait existe ; en réalité il est discret (module 09).
4. Pas d'arbitrage                   -> le prix ne dépend PAS de mu (rendement espéré).

L'idée clé : un call couvert en delta est localement sans risque, donc il doit
rapporter r. Cela donne l'EDP de Black-Scholes :
       dV/dt + (r - q) S dV/dS + 1/2 sigma^2 S^2 d2V/dS2 - r V = 0
dont la solution pour un call européen est la formule ci-dessous.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm

__all__ = [
    "d1_d2", "bs_price", "bs_call", "bs_put", "black76_price",
    "garman_kohlhagen_price", "forward_price", "put_call_parity_gap",
    "prob_itm", "N", "n",
]

N = norm.cdf  # fonction de répartition de la loi normale centrée réduite
n = norm.pdf  # densité de la loi normale centrée réduite


def forward_price(S, T, r, q=0.0):
    """Prix forward F = S * e^{(r - q) T}.

    Pourquoi ? Acheter S aujourd'hui coûte S, financé au taux r (coût de portage),
    mais on encaisse le dividende q. Sinon : arbitrage cash-and-carry.
    """
    return S * np.exp((r - q) * T)


def d1_d2(S, K, T, r, sigma, q=0.0):
    """Calcule d1 et d2.

    d1 = [ ln(S/K) + (r - q + sigma^2 / 2) T ] / (sigma sqrt(T))
    d2 = d1 - sigma sqrt(T)

    Interprétation :
    - ln(F/K) / (sigma sqrt T) mesure "combien d'écarts-types" le forward est
      au-dessus du strike : c'est la moneyness standardisée.
    - N(d2) = probabilité risque-neutre que l'option finisse dans la monnaie (S_T > K).
    - N(d1) = delta du call (sans dividende) = probabilité d'exercice sous la
      mesure où l'action sert de numéraire.
    """
    S, K, T, sigma = map(np.asarray, (S, K, T, sigma))
    vol_sqrt_t = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma**2) * T) / vol_sqrt_t
    d2 = d1 - vol_sqrt_t
    return d1, d2


def bs_price(S, K, T, r, sigma, q=0.0, option="call"):
    """Prix Black-Scholes-Merton d'une option européenne.

    Call : C = S e^{-qT} N(d1) - K e^{-rT} N(d2)
    Put  : P = K e^{-rT} N(-d2) - S e^{-qT} N(-d1)

    Lecture "trader" du call :
    - S e^{-qT} N(d1)  : valeur de ce que tu RECEVRAS (l'action) si exercice,
    - K e^{-rT} N(d2)  : valeur actualisée de ce que tu PAIERAS (le strike)
                         pondérée par la probabilité d'exercice.

    Cas limites gérés : T -> 0 ou sigma -> 0 renvoient la valeur intrinsèque
    (actualisée du forward).
    """
    option = option.lower()
    if option not in ("call", "put"):
        raise ValueError("option doit valoir 'call' ou 'put'")
    S, K, T, sigma = np.broadcast_arrays(*map(lambda x: np.asarray(x, float), (S, K, T, sigma)))
    out = np.empty_like(S, dtype=float)
    small = (T <= 1e-12) | (sigma <= 1e-12)
    # Valeur "intrinsèque forward" pour les cas dégénérés
    if small.any():
        Fd = S[small] * np.exp(-q * T[small])
        Kd = K[small] * np.exp(-r * T[small])
        out[small] = np.maximum(Fd - Kd, 0) if option == "call" else np.maximum(Kd - Fd, 0)
    ok = ~small
    if ok.any():
        d1, d2 = d1_d2(S[ok], K[ok], T[ok], r, sigma[ok], q)
        dfq, dfr = np.exp(-q * T[ok]), np.exp(-r * T[ok])
        if option == "call":
            out[ok] = S[ok] * dfq * N(d1) - K[ok] * dfr * N(d2)
        else:
            out[ok] = K[ok] * dfr * N(-d2) - S[ok] * dfq * N(-d1)
    return out.item() if out.ndim == 0 else out


def bs_call(S, K, T, r, sigma, q=0.0):
    """Raccourci pour un call européen."""
    return bs_price(S, K, T, r, sigma, q, "call")


def bs_put(S, K, T, r, sigma, q=0.0):
    """Raccourci pour un put européen."""
    return bs_price(S, K, T, r, sigma, q, "put")


def black76_price(F, K, T, r, sigma, option="call"):
    """Modèle de Black (1976) : options sur futures / forwards.

    C = e^{-rT} [F N(d1) - K N(d2)],  d1 = [ln(F/K) + sigma^2 T / 2] / (sigma sqrt T)

    Pourquoi ? Un future ne coûte rien à acheter : son "drift" risque-neutre est
    nul. C'est BSM avec q = r. Utilisé pour : options sur futures de taux,
    commodities, caps/floors, swaptions (avec l'annuité à la place de e^{-rT}).
    """
    return bs_price(F, K, T, r, sigma, q=r, option=option)


def garman_kohlhagen_price(S, K, T, r_dom, r_for, sigma, option="call"):
    """Garman-Kohlhagen : options de change (FX).

    La devise étrangère rapporte le taux étranger r_for : elle se comporte
    comme une action versant un dividende continu q = r_for.
    S est coté en devise domestique par unité de devise étrangère (ex. EURUSD
    = USD par EUR, domestique = USD).
    """
    return bs_price(S, K, T, r_dom, sigma, q=r_for, option=option)


def prob_itm(S, K, T, r, sigma, q=0.0, option="call"):
    """Probabilité risque-neutre de finir dans la monnaie : N(d2) (call) ou N(-d2) (put).

    Attention : c'est une probabilité sous Q (monde risque-neutre), pas la
    probabilité "réelle". Utile pour le pricing de digitales.
    """
    _, d2 = d1_d2(S, K, T, r, sigma, q)
    return N(d2) if option == "call" else N(-d2)


def put_call_parity_gap(C, P, S, K, T, r, q=0.0):
    """Écart à la parité call-put : (C - P) - (S e^{-qT} - K e^{-rT}).

    Doit être ~0. S'il est > 0 : le call est cher relativement au put ->
    vendre call, acheter put, acheter l'action (conversion) et encaisser l'écart.
    S'il est < 0 : reversal (inverse).
    """
    return (C - P) - (S * np.exp(-q * T) - K * np.exp(-r * T))
