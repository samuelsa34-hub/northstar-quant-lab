"""
exotics.py — Options exotiques : formules fermées et Monte-Carlo.
=================================================================

Références : Bouzoubaa & Osseiran, "Exotic Options and Hybrids" (2010),
ch. 7-15 ; Hull, "Options, futures et autres actifs dérivés", ch. 26.

Contenu
-------
- Digitales (cash-or-nothing, asset-or-nothing) + réplication par call spread
- Barrières (8 types, formules de Reiner-Rubinstein, sans rebate)
- Correction de Broadie-Glasserman pour barrières à observation discrète
- Lookback à strike flottant (Goldman-Sosin-Gatto)
- Option d'échange (Margrabe), quanto, chooser
- Monte-Carlo : autocall (Phoenix/Athena), worst-of put, cliquet, basket,
  Himalaya, Napoléon
"""
from __future__ import annotations

import numpy as np

from .black_scholes import N, bs_price
from .monte_carlo import correlated_gbm_paths, gbm_paths

__all__ = ["digital_cash", "digital_asset", "digital_call_spread_replication",
           "barrier_price", "bgk_shift", "lookback_floating_call", "lookback_floating_put",
           "margrabe_exchange", "quanto_price", "chooser_simple",
           "mc_barrier", "mc_autocall", "mc_worst_of_put", "mc_cliquet", "mc_basket",
           "mc_himalaya", "mc_napoleon"]


# ---------------------------------------------------------------------------
# Digitales
# ---------------------------------------------------------------------------
def _d(S, K, T, r, sigma, q):
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    return d1, d1 - sigma * np.sqrt(T)


def digital_cash(S, K, T, r, sigma, q=0.0, option="call", cash=1.0):
    """Cash-or-nothing : paie `cash` si S_T > K (call) ou S_T < K (put).

    Prix = cash e^{-rT} N(±d2) : probabilité risque-neutre actualisée.
    Risque : delta ÉNORME près du strike à l'approche de l'échéance (le payoff
    saute de 0 à 1) -> on la couvre/booke comme un call spread serré.
    """
    _, d2 = _d(S, K, T, r, sigma, q)
    return cash * np.exp(-r * T) * (N(d2) if option == "call" else N(-d2))


def digital_asset(S, K, T, r, sigma, q=0.0, option="call"):
    """Asset-or-nothing : paie S_T si S_T > K. Prix = S e^{-qT} N(d1).

    Décomposition fondamentale : call vanille = asset-or-nothing - K x cash-or-nothing.
    """
    d1, _ = _d(S, K, T, r, sigma, q)
    return S * np.exp(-q * T) * (N(d1) if option == "call" else N(-d1))


def digital_call_spread_replication(S, K, T, r, sigma_fn, q=0.0, eps=0.5):
    """Digitale = limite de (C(K - eps) - C(K + eps)) / (2 eps).

    Avec un SMILE, la digitale vaut  e^{-rT} N(d2) - vega(K) x dsigma/dK :
    un skew négatif (dsigma/dK < 0) RENCHÉRIT la digitale call.
    sigma_fn(K) -> vol implicite du strike K.
    """
    c1 = bs_price(S, K - eps, T, r, sigma_fn(K - eps), q, "call")
    c2 = bs_price(S, K + eps, T, r, sigma_fn(K + eps), q, "call")
    return (c1 - c2) / (2 * eps)


# ---------------------------------------------------------------------------
# Barrières (observation continue)
# ---------------------------------------------------------------------------
def barrier_price(S, K, H, T, r, sigma, q=0.0, option="call", barrier="down-and-out"):
    """8 barrières européennes (Reiner & Rubinstein 1991), rebate nul.

    barrier in {'down-and-in','down-and-out','up-and-in','up-and-out'}
    Parité in-out : knock-in + knock-out = vanille (une seule des deux survit).
    """
    btype = barrier.lower()
    vanilla = bs_price(S, K, T, r, sigma, q, option)
    down = btype.startswith("down")
    # Barrière déjà touchée ?
    if (down and S <= H) or (not down and S >= H):
        return vanilla if btype.endswith("in") else 0.0
    b = r - q
    sq = sigma * np.sqrt(T)
    mu = (b - 0.5 * sigma**2) / sigma**2
    phi = 1 if option == "call" else -1
    eta = 1 if down else -1
    x1 = np.log(S / K) / sq + (1 + mu) * sq
    x2 = np.log(S / H) / sq + (1 + mu) * sq
    y1 = np.log(H**2 / (S * K)) / sq + (1 + mu) * sq
    y2 = np.log(H / S) / sq + (1 + mu) * sq
    dq, dr = np.exp((b - r) * T), np.exp(-r * T)
    A = phi * S * dq * N(phi * x1) - phi * K * dr * N(phi * x1 - phi * sq)
    B = phi * S * dq * N(phi * x2) - phi * K * dr * N(phi * x2 - phi * sq)
    Cc = phi * S * dq * (H / S) ** (2 * (mu + 1)) * N(eta * y1) - phi * K * dr * (H / S) ** (2 * mu) * N(eta * y1 - eta * sq)
    D = phi * S * dq * (H / S) ** (2 * (mu + 1)) * N(eta * y2) - phi * K * dr * (H / S) ** (2 * mu) * N(eta * y2 - eta * sq)
    if option == "call" and down:
        kin = Cc if K > H else A - B + D
    elif option == "call" and not down:
        kin = A if K > H else B - Cc + D
    elif option == "put" and down:
        kin = B - Cc + D if K > H else A
    else:
        kin = A - B + D if K > H else Cc
    kin = float(max(kin, 0.0))
    return kin if btype.endswith("in") else float(max(vanilla - kin, 0.0))


def bgk_shift(H, sigma, dt, up=True):
    """Broadie-Glasserman-Kou (1997) : barrière discrète ≈ barrière continue décalée
    de H e^{± 0.5826 sigma sqrt(dt)} (on éloigne la barrière du spot)."""
    beta = 0.5826
    return H * np.exp((1 if up else -1) * beta * sigma * np.sqrt(dt))


def mc_barrier(S, K, H, T, r, sigma, q=0.0, option="call", barrier="down-and-out",
               steps=252, n_paths=100000, seed=0):
    """Barrière à observation DISCRÈTE (quotidienne par défaut) par MC."""
    p = gbm_paths(S, T, r, sigma, q, steps, n_paths, True, seed)
    down = barrier.startswith("down")
    hit = (p[:, 1:].min(1) <= H) if down else (p[:, 1:].max(1) >= H)
    ST = p[:, -1]
    pay = np.maximum(ST - K, 0) if option == "call" else np.maximum(K - ST, 0)
    alive = hit if barrier.endswith("in") else ~hit
    return float(np.exp(-r * T) * np.mean(pay * alive))


# ---------------------------------------------------------------------------
# Lookback, échange, quanto, chooser
# ---------------------------------------------------------------------------
def lookback_floating_call(S, T, r, sigma, q=0.0, S_min=None):
    """Call lookback à strike flottant : paie S_T - min(S_t). (Goldman-Sosin-Gatto 1979)

    "Acheter au plus bas" : toujours exercé, donc toujours > call ATM. r != q requis.
    """
    Sm = S if S_min is None else S_min
    b = r - q
    sq = sigma * np.sqrt(T)
    a1 = (np.log(S / Sm) + (b + 0.5 * sigma**2) * T) / sq
    a2 = a1 - sq
    a3 = (np.log(S / Sm) + (-b + 0.5 * sigma**2) * T) / sq
    Y1 = -2 * (b - 0.5 * sigma**2) * np.log(S / Sm) / sigma**2
    k = sigma**2 / (2 * b)
    return float(S * np.exp(-q * T) * N(a1) - S * np.exp(-q * T) * k * N(-a1)
                 - Sm * np.exp(-r * T) * (N(a2) - k * np.exp(Y1) * N(-a3)))


def lookback_floating_put(S, T, r, sigma, q=0.0, S_max=None):
    """Put lookback à strike flottant : paie max(S_t) - S_T ("vendre au plus haut")."""
    Sx = S if S_max is None else S_max
    b = r - q
    sq = sigma * np.sqrt(T)
    b1 = (np.log(Sx / S) + (-b + 0.5 * sigma**2) * T) / sq
    b2 = b1 - sq
    b3 = (np.log(Sx / S) + (b - 0.5 * sigma**2) * T) / sq
    Y2 = 2 * (b - 0.5 * sigma**2) * np.log(Sx / S) / sigma**2
    k = sigma**2 / (2 * b)
    return float(Sx * np.exp(-r * T) * (N(b1) - k * np.exp(Y2) * N(-b3))
                 + S * np.exp(-q * T) * k * N(-b2) - S * np.exp(-q * T) * N(b2))


def margrabe_exchange(S1, S2, T, sigma1, sigma2, rho, q1=0.0, q2=0.0):
    """Option d'échanger l'actif 1 contre l'actif 2 : paie max(S2_T - S1_T, 0).

    sigma^2 = sigma1^2 + sigma2^2 - 2 rho sigma1 sigma2 : la vol du RATIO S2/S1.
    Pas de r : l'actif 1 sert de numéraire. Plus la corrélation est forte, moins
    l'option vaut (les deux actifs bougent ensemble). Base de l'outperformance.
    """
    s = np.sqrt(sigma1**2 + sigma2**2 - 2 * rho * sigma1 * sigma2)
    d1 = (np.log(S2 / S1) + (q1 - q2 + 0.5 * s**2) * T) / (s * np.sqrt(T))
    return float(S2 * np.exp(-q2 * T) * N(d1) - S1 * np.exp(-q1 * T) * N(d1 - s * np.sqrt(T)))


def quanto_price(S, K, T, r_dom, r_for, sigma_s, sigma_fx, rho, q=0.0, option="call", fx_fixed=1.0):
    """Option quanto : payoff max(S_T - K, 0) en devise ÉTRANGÈRE de l'actif,
    payé en devise domestique au taux de change FIXE fx_fixed.

    Ajustement de drift : q_eff = q + rho sigma_S sigma_FX (FX coté DOM par FOR).
    Si rho > 0 (actif et devise montent ensemble), le forward quanto est plus bas.
    Le vendeur porte un risque de CORRÉLATION (Bouzoubaa ch. 7.4).
    """
    F = S * np.exp((r_for - q - rho * sigma_s * sigma_fx) * T)
    return fx_fixed * bs_price(F, K, T, r_dom, sigma_s, q=r_dom, option=option)


def chooser_simple(S, K, T, t_choose, r, sigma, q=0.0):
    """Chooser : en t_choose, le détenteur choisit call ou put (même K, T).

    Par parité : chooser = call(K, T) + put(K e^{-(r-q)(T-t)}, t) x e^{-q(T-t)} sur spot ajusté.
    Il vaut moins qu'un straddle (on ne garde qu'une jambe) mais plus que chacune.
    """
    tau = T - t_choose
    c = bs_price(S, K, T, r, sigma, q, "call")
    p = bs_price(S * np.exp(-q * tau), K * np.exp(-r * tau), t_choose, r, sigma, q, "put")
    return float(c + p)


# ---------------------------------------------------------------------------
# Produits structurés par Monte-Carlo
# ---------------------------------------------------------------------------
def mc_autocall(S0=100.0, T=5.0, r=0.03, sigma=0.25, q=0.02, obs_per_year=1, autocall_level=1.0,
                coupon=0.08, coupon_barrier=None, memory=True, pdi_barrier=0.6, n_paths=100000, seed=0):
    """Autocall (note athéna / phoenix si coupon_barrier) — valeur pour 100 de nominal.

    Mécanique à chaque date d'observation i :
      - si S_i >= autocall_level x S0 : remboursement anticipé 100 + coupons dus, fin ;
      - (phoenix) si S_i >= coupon_barrier x S0 : coupon payé (+ coupons mémorisés) ;
      - à maturité, si non rappelé : 100 si S_T >= pdi_barrier x S0, sinon 100 x S_T/S0
        (l'investisseur est SHORT un put down-and-in).
    Retour : prix, probabilité de rappel par date, durée de vie moyenne.
    """
    n_obs = int(round(T * obs_per_year))
    steps = n_obs * 21
    paths = gbm_paths(S0, T, r, sigma, q, steps, n_paths, True, seed)
    obs_idx = np.arange(1, n_obs + 1) * 21
    times = obs_idx / steps * T
    alive = np.ones(n_paths, bool)
    pv = np.zeros(n_paths)
    life = np.full(n_paths, T)
    missed = np.zeros(n_paths)
    call_prob = []
    cpn = coupon / obs_per_year
    for j, (idx, t) in enumerate(zip(obs_idx, times)):
        perf = paths[:, idx] / S0
        df = np.exp(-r * t)
        if coupon_barrier is not None:  # Phoenix
            pay_c = alive & (perf >= coupon_barrier)
            amount = cpn * 100 * (1 + (missed if memory else 0))
            pv += np.where(pay_c, amount * df, 0)
            missed = np.where(pay_c, 0, missed + alive)
        last = j == n_obs - 1
        called = alive & (perf >= autocall_level)
        if coupon_barrier is None:  # Athena : coupon cumulé payé au rappel
            pv += np.where(called, (100 + cpn * 100 * (j + 1)) * df, 0)
        else:
            pv += np.where(called, 100 * df, 0)
        call_prob.append(called.mean())
        life = np.where(called, t, life)
        alive &= ~called
        if last:
            prot = perf >= pdi_barrier
            pv += np.where(alive & prot, 100 * df, 0)
            pv += np.where(alive & ~prot, 100 * perf * df, 0)
    return {"price": float(pv.mean()), "call_probabilities": np.round(call_prob, 4),
            "expected_life": float(life.mean()), "prob_capital_loss": float((alive & (paths[:, -1] / S0 < pdi_barrier)).mean())}


def mc_worst_of_put(S0, K_pct, T, r, sigmas, corr, q=None, n_paths=100000, seed=0):
    """Put sur le PIRE de plusieurs actifs : paie max(K - min_i(S_i,T/S_i,0), 0) (en %).

    Plus la corrélation baisse, plus le worst-of s'éloigne : le put worst-of vaut
    PLUS. Le vendeur (structureur d'un autocall worst-of) est donc LONG corrélation.
    """
    p = correlated_gbm_paths(S0, T, r, sigmas, corr, q, 1, n_paths, seed)
    perf = p[:, :, -1] / np.asarray(S0, float)[:, None]
    worst = perf.min(axis=0)
    return float(np.exp(-r * T) * np.maximum(K_pct - worst, 0).mean())


def mc_basket(S0, weights, K_pct, T, r, sigmas, corr, q=None, option="call", n_paths=100000, seed=0):
    """Option sur panier pondéré de performances. Corrélation basse -> panier moins volatil -> moins cher."""
    p = correlated_gbm_paths(S0, T, r, sigmas, corr, q, 1, n_paths, seed)
    perf = p[:, :, -1] / np.asarray(S0, float)[:, None]
    B = np.asarray(weights) @ perf
    pay = np.maximum(B - K_pct, 0) if option == "call" else np.maximum(K_pct - B, 0)
    return float(np.exp(-r * T) * pay.mean())


def mc_cliquet(S0=100.0, T=3.0, r=0.03, sigma=0.2, q=0.0, n_periods=12, local_cap=0.05, local_floor=-0.03,
               global_floor=0.0, n_paths=100000, seed=0):
    """Cliquet (ratchet) : somme des rendements périodiques cappés/floorés, floor global.

    Payoff (en % du nominal) = max( sum_i min(max(R_i, floor_l), cap_l), floor_g ).
    Produit de VOL FORWARD et de skew forward (Bouzoubaa ch. 13) : très sensible
    au modèle (local vol vs stochastic vol donnent des prix différents).
    """
    p = gbm_paths(S0, T, r, sigma, q, n_periods, n_paths, True, seed)
    R = p[:, 1:] / p[:, :-1] - 1
    s = np.clip(R, local_floor, local_cap).sum(1)
    return float(np.exp(-r * T) * np.maximum(s, global_floor).mean())


def mc_himalaya(S0, T, r, sigmas, corr, q=None, n_paths=50000, seed=0):
    """Himalaya (mountain range, Bouzoubaa ch. 15) : à chaque date, on retient la
    MEILLEURE performance parmi les actifs restants, puis on retire cet actif.
    Payoff = max(moyenne des performances retenues, 0)."""
    n = len(S0)
    p = correlated_gbm_paths(S0, T, r, sigmas, corr, q, n, n_paths, seed)
    perf = p[:, :, 1:] / np.asarray(S0, float)[:, None, None] - 1
    removed = np.zeros((n, n_paths), bool)
    kept = np.zeros(n_paths)
    for t in range(n):
        x = np.where(removed, -np.inf, perf[:, :, t])
        best = x.argmax(0)
        kept += x[best, np.arange(n_paths)]
        removed[best, np.arange(n_paths)] = True
    return float(np.exp(-r * T) * np.maximum(kept / n, 0).mean())


def mc_napoleon(S0=100.0, T=3.0, r=0.03, sigma=0.2, q=0.0, coupon=0.08, periods_per_year=12, n_paths=100000, seed=0):
    """Napoléon (Bouzoubaa ch. 14.3) : coupon annuel = max(0, C + pire rendement mensuel de l'année).

    L'investisseur est short des puts forward-start : très exposé au skew forward.
    """
    n = int(T * periods_per_year)
    p = gbm_paths(S0, T, r, sigma, q, n, n_paths, True, seed)
    R = (p[:, 1:] / p[:, :-1] - 1).reshape(n_paths, int(T), periods_per_year)
    cps = np.maximum(0, coupon + R.min(axis=2))
    dfs = np.exp(-r * np.arange(1, int(T) + 1))
    return float((cps * dfs).sum(1).mean() * 100 + 100 * np.exp(-r * T))
