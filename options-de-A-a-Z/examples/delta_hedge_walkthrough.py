"""Étude de cas pas à pas : un market maker VEND 10 calls (quotité 100) ATM 1 mois et les couvre chaque jour.
Lancer : python examples/delta_hedge_walkthrough.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from optionslab.black_scholes import bs_price
from optionslab import greeks as G
from optionslab.hedging import simulate_delta_hedge

N_OPT = 1000            # 10 contrats x 100
K, T_days, vol = 100.0, 30, 0.20
path = simulate_delta_hedge(S0=100, K=K, T=T_days/365, sigma_implied=vol, sigma_realized=vol,
                            n_rebal=T_days, position=-1, seed=11)["path"]
cash = N_OPT * bs_price(path[0], K, T_days/365, 0, vol)   # prime encaissée (r = 0 pour simplifier)
shares = 0.0
rows = []
for d in range(T_days + 1):
    S = path[d]; tau = (T_days - d) / 365
    if tau > 0:
        delta = G.delta(S, K, tau, 0, vol); gam = G.gamma(S, K, tau, 0, vol); th = G.theta(S, K, tau, 0, vol)
        opt = bs_price(S, K, tau, 0, vol)
    else:
        delta = 1.0 if S > K else 0.0; gam = th = 0.0; opt = max(S - K, 0)
    target = N_OPT * delta          # short calls => on détient +delta actions
    trade = target - shares
    cash -= trade * S
    shares = target
    mtm = cash + shares * S - N_OPT * opt
    rows.append((d, S, delta, gam * N_OPT, th * N_OPT, trade, shares, mtm))
print(f"{'Jour':>4} {'Spot':>7} {'Delta':>6} {'Gamma pos':>9} {'Theta/j':>8} {'Achat(+)/Vente(-)':>17} {'Actions':>8} {'P&L cumulé':>10}")
for r in rows:
    print(f"{r[0]:4d} {r[1]:7.2f} {r[2]:6.3f} {-r[3]:9.2f} {-r[4]:8.2f} {r[5]:17.0f} {r[6]:8.0f} {r[7]:10.2f}")
