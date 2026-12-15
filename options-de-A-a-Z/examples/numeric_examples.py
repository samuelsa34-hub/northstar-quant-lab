"""Tous les exemples chiffrés du cours, recalculables. Lancer : python examples/numeric_examples.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from optionslab.black_scholes import bs_price, d1_d2, N, black76_price, garman_kohlhagen_price
from optionslab import greeks as G
from optionslab.implied_vol import implied_vol, brenner_subrahmanyam
from optionslab.binomial import one_step_replication, crr_price, crr_tree
from optionslab.monte_carlo import mc_european, mc_asian_arithmetic, geometric_asian_price, lsm_american
from optionslab.finite_difference import crank_nicolson
from optionslab.strategies import CATALOG
from optionslab.hedging import gamma_theta_breakeven_move, simulate_delta_hedge, hedge_pnl_distribution
from optionslab import exotics as X
from optionslab.vol_derivatives import variance_swap_strike, vol_swap_convexity_adjustment
from optionslab.models import heston_price, merton_jump_price, sabr_implied_vol
from optionslab.risk import Book, Position


def h(t):
    print("\n" + "=" * 70 + f"\n{t}\n" + "=" * 70)


h("M05 — Black-Scholes : S=100, K=100, T=1, r=3 %, q=0, vol=20 %")
S, K, T, r, s = 100, 100, 1.0, 0.03, 0.20
d1, d2 = d1_d2(S, K, T, r, s)
print(f"d1={d1:.4f} d2={d2:.4f} N(d1)={N(d1):.4f} N(d2)={N(d2):.4f}")
c, p = bs_price(S, K, T, r, s), bs_price(S, K, T, r, s, option="put")
print(f"Call={c:.4f} Put={p:.4f}  C-P={c-p:.4f}  S-Ke^-rT={S-K*np.exp(-r*T):.4f}")
print(f"Hull 42/40/0.5/10%/20% : call={bs_price(42,40,0.5,0.1,0.2):.4f} put={bs_price(42,40,0.5,0.1,0.2,option='put'):.4f}")
print(f"Dividende q=2 % : call={bs_price(S,K,T,r,s,0.02):.4f}")
print(f"Black76 F=100 K=100 T=1 r=3% vol 20% : {black76_price(100,100,1,0.03,0.2):.4f}")
print(f"GK EURUSD 1.08 K 1.10 T 0.5 rUSD 4.5% rEUR 2.5% vol 8% : call EUR = {garman_kohlhagen_price(1.08,1.10,0.5,0.045,0.025,0.08):.5f} USD")

h("M06 — Grecques du call ATM 1 an (même option)")
for k_, v in G.greeks(S, K, T, r, s).items():
    print(f"  {k_:6s} = {v: .5f}")
print("Put :", {k_: round(float(v), 5) for k_, v in G.greeks(S, K, T, r, s, option='put').items()})
print("Call ATM 1 semaine :", {k_: round(float(v), 5) for k_, v in G.greeks(S, K, 7/365, r, s).items()})
print("Call 110 1 an :", {k_: round(float(v), 5) for k_, v in G.greeks(S, 110, T, r, s).items()})
print(f"Dollar gamma 1% = {G.dollar_gamma(S,K,T,r,s):.4f}")

h("M02 — Bornes, parité")
print(f"Call 1 an ATM : borne basse {max(S-K*np.exp(-r*T),0):.4f}, prix {c:.4f}, borne haute {S}")

h("M03 — Binomial une période : S=100 u=1.1 d=0.9 r=5% dt=1 K=100")
print(one_step_replication(100, 100, 1.1, 0.9, 0.05, 1.0))
tr = crr_tree(100, 100, 1, 0.05, 0.2, steps=3, option="put", american=True)
print("u,d,p =", round(tr["u"], 4), round(tr["d"], 4), round(tr["p"], 4))
for i in range(4):
    print(f"  t{i}: S={np.round(tr['spots'][i],2)} V={np.round(tr['values'][i],3)} exo={tr['early_exercise'][i]}")
print(f"Put américain 100/100/1an/5%/20% : CRR500={crr_price(100,100,1,0.05,0.2,steps=500,option='put',american=True):.4f} "
      f"européen BS={bs_price(100,100,1,0.05,0.2,option='put'):.4f}")
for n in (10, 50, 100, 500):
    print(f"  CRR call N={n}: {crr_price(100,100,1,0.05,0.2,steps=n):.4f}")

h("M04 — GBM")
print(f"E[S_T]=S e^(rT)={100*np.exp(0.03):.4f} ; médiane S e^((r-s²/2)T)={100*np.exp(0.03-0.02):.4f}")

h("M07 — Vol implicite")
print(f"Brenner : 0.4*100*0.2*1 = {0.4*100*0.2:.2f} vs BS (r=0) {bs_price(100,100,1,0,0.2):.4f}")
print(f"IV d'un call 100/100 1an r3% à 10.00 : {implied_vol(10.0,100,100,1,0.03):.4%}")
print(f"Règle des 16 : vol 20 % -> move quotidien {0.2/16:.2%}")

h("M09 — Gamma/theta, delta hedge")
print(f"Breakeven quotidien vol 20 % (365j) = {gamma_theta_breakeven_move(0.2):.3%} ; (252j) = {0.2/np.sqrt(252):.3%}")
g = G.gamma(100, 100, 30/365, 0, 0.2); th = G.theta(100, 100, 30/365, 0, 0.2)
print(f"Call ATM 1 mois r=0 : gamma={g:.5f} theta/j={th:.5f}; P&L gamma move 1% = {0.5*g*1**2:.5f}, 2% = {0.5*g*4:.5f}")
for sr in (0.15, 0.2, 0.25):
    d = hedge_pnl_distribution(n_sims=2000, sigma_implied=0.2, sigma_realized=sr, n_rebal=63, seed=1)
    print(f"  long call 3m couvert, vol réalisée {sr:.0%}: moyenne {d['mean']:+.3f}, std {d['std']:.3f}")
print(f"  vega call ATM 3m = {G.vega(100,100,0.25,0,0.2):.4f} par pt -> 5 pts = {5*G.vega(100,100,0.25,0,0.2):.3f}")

h("CAS 1 — Vendeur d'un call 1 mois, couverture quotidienne")
res = simulate_delta_hedge(S0=100, K=100, T=30/365, sigma_implied=0.2, sigma_realized=0.2, n_rebal=30, position=-1, seed=11)
pth = res["path"]
for i in [0, 5, 10, 15, 20, 25, 28, 29, 30]:
    tau = max((30 - i) / 365, 1e-9)
    print(f"  j{i:2d} S={pth[i]:7.2f} delta={G.delta(pth[i],100,tau,0,0.2):.3f} call={bs_price(pth[i],100,tau,0,0.2):.3f}")
print(f"  P&L final {res['pnl']:+.3f}, prime {res['premium']:.3f}")

h("CAS 2 — Pin risk : 10 000 calls K=100 vendus, J-1 et 1h avant")
for S_ in (99.0, 99.5, 100, 100.5, 101):
    print(f"  S={S_}: delta J-1={G.delta(S_,100,1/365,0,0.2):.3f}  1h={G.delta(S_,100,1/(365*24),0,0.2):.3f}  gamma J-1={G.gamma(S_,100,1/365,0,0.2):.4f}")

h("CAS 3 — Earnings vol crush : straddle ATM 7 jours, vol 60 % -> 30 % le lendemain")
pre = bs_price(100,100,7/365,0.03,0.6)+bs_price(100,100,7/365,0.03,0.6,option='put')
print(f"  Straddle avant = {pre:.3f} ; move implicite ≈ {pre/100:.2%}")
for move in (0, 3, 5, 8, -8):
    post = bs_price(100+move,100,6/365,0.03,0.3)+bs_price(100+move,100,6/365,0.03,0.3,option='put')
    print(f"  move {move:+d}% -> straddle {post:.3f}, P&L acheteur {post-pre:+.3f}")
# variance de l'événement
sig_ex = np.sqrt((0.6**2*7/365 - 0.3**2*6/365)*365)
print(f"  Vol 'événement' implicite (1 jour) : {sig_ex:.1%} annualisée -> move 1 jour {sig_ex/np.sqrt(365):.2%}")

h("CAS 4 — Krach -15 % et vol +15 pts sur un short put 90 / long put 100 1x2 (book)")
b = Book([Position("put", -20, 90, 0.25, 0.26), Position("put", 10, 100, 0.25, 0.21)], S=100)
print("  grecques:", {k_: round(v, 1) for k_, v in b.greeks().items()})
print(f"  valeur {b.value():.1f} ; après -15%/+15pts : {b.value(85, 0.15, 1/365)-b.value():+.1f} ; -30%/+25pts : {b.value(70,0.25,1/365)-b.value():+.1f}")

h("CAS 5 — P&L explain")
b2 = Book([Position("call", 50, 100, 0.25, 0.2), Position("stock", -2800)], S=100)
print("  greeks", {k_: round(v, 2) for k_, v in b2.greeks().items()})
print("  ", {k_: round(v, 2) for k_, v in b2.pnl_explain(103, 0.02, 1).items()})

h("M10 — Numérique")
print(f"MC européen : {mc_european(100,100,1,0.05,0.2)}")
print(f"Asian arith : {mc_asian_arithmetic(100,100,1,0.05,0.2,n_fix=12,n_paths=100000)}  géométrique {geometric_asian_price(100,100,1,0.05,0.2,n_fix=12):.4f}")
print(f"LSM put am : {lsm_american(100,100,1,0.05,0.2):.4f} ; CN am : {crank_nicolson(100,100,1,0.05,0.2,option='put',american=True):.4f}")

h("M11 — Exotiques (S=100, T=1, r=3 %, vol 25 %)")
v = bs_price(100, 100, 1, 0.03, 0.25)
print(f"vanille {v:.4f}")
for typ, H in [("down-and-out", 80), ("down-and-in", 80), ("up-and-out", 130), ("up-and-in", 130)]:
    print(f"  call {typ} H={H}: {X.barrier_price(100,100,H,1,0.03,0.25,0,'call',typ):.4f}")
print(f"  put down-and-in H=70 K=100 : {X.barrier_price(100,100,70,1,0.03,0.25,0,'put','down-and-in'):.4f} vs put {bs_price(100,100,1,0.03,0.25,option='put'):.4f}")
print(f"  digitale cash 100 : {100*X.digital_cash(100,100,1,0.03,0.25):.4f}")
sk = lambda k: 0.25 - 0.15*np.log(k/100)
print(f"  digitale avec skew (call spread) : {100*X.digital_call_spread_replication(100,100,1,0.03,sk):.4f}")
print(f"  lookback call flottant : {X.lookback_floating_call(100,1,0.03,0.25):.4f}")
print(f"  Margrabe S1=S2=100 vols 25/30 rho .5 : {X.margrabe_exchange(100,100,1,0.25,0.3,0.5):.4f}")
print(f"  quanto rho=-0.3 volFX 10% : {X.quanto_price(100,100,1,0.03,0.04,0.25,0.10,-0.3):.4f} ; rho=+0.3 : {X.quanto_price(100,100,1,0.03,0.04,0.25,0.10,0.3):.4f}")
print(f"  chooser t=0.5 : {X.chooser_simple(100,100,1,0.5,0.03,0.25):.4f}")
ac = X.mc_autocall(T=5, r=0.03, sigma=0.25, q=0.02, coupon=0.08, pdi_barrier=0.6, n_paths=60000)
print(f"  autocall athena 5 ans cpn 8 % : {ac}")
ph = X.mc_autocall(T=5, r=0.03, sigma=0.25, q=0.02, coupon=0.07, coupon_barrier=0.7, pdi_barrier=0.6, obs_per_year=1, n_paths=60000)
print(f"  phoenix 5 ans cpn 7 % barrière coupon 70 % : {ph}")
corr = lambda rho: np.array([[1, rho, rho], [rho, 1, rho], [rho, rho, 1]])
for rho in (0.2, 0.5, 0.8):
    print(f"  worst-of put 3 actifs ATM 1an rho={rho} : {X.mc_worst_of_put([100]*3,1.0,1,0.03,[0.25]*3,corr(rho),n_paths=60000)*100:.3f} %")
    print(f"  basket call 3 actifs rho={rho} : {X.mc_basket([100]*3,[1/3]*3,1.0,1,0.03,[0.25]*3,corr(rho),n_paths=60000)*100:.3f} %")
print(f"  cliquet 3 ans mensuel cap 5 % floor -3 % : {X.mc_cliquet()*100:.3f} %")
print(f"  himalaya 3 actifs rho .5 : {X.mc_himalaya([100]*3,3,0.03,[0.25]*3,corr(0.5))*100:.3f} %")
print(f"  napoléon 3 ans 8 % : {X.mc_napoleon():.3f}")

h("M12 — Var swap")
print(f"  smile plat 25 % : {variance_swap_strike(100,1,0.03,0,lambda k:0.25):.4%}")
print(f"  skew : {variance_swap_strike(100,1,0.03,0,sk):.4%} (vol ATM 25 %)")
print(f"  vol swap approx (K_var 26 %, var de la var 0.002) : {vol_swap_convexity_adjustment(0.26, 0.002):.4%}")

h("M13 — Modèles")
print(f"  Heston v0=.04 k=2 th=.04 xi=.5 rho=-.7 : K=80 {heston_price(100,80,1,0.03,0.04,2,0.04,0.5,-0.7):.4f} "
      f"K=100 {heston_price(100,100,1,0.03,0.04,2,0.04,0.5,-0.7):.4f} K=120 {heston_price(100,120,1,0.03,0.04,2,0.04,0.5,-0.7):.4f}")
for Kh in (80, 90, 100, 110, 120):
    ph_ = heston_price(100, Kh, 1, 0.03, 0.04, 2, 0.04, 0.5, -0.7)
    print(f"    IV Heston K={Kh}: {implied_vol(ph_,100,Kh,1,0.03):.2%}")
for Kh in (80, 100, 120):
    pm = merton_jump_price(100, Kh, 0.25, 0.03, 0.15, 1.0, -0.1, 0.1)
    print(f"    IV Merton 3m K={Kh}: {implied_vol(pm,100,Kh,0.25,0.03):.2%}")
for Kh in (80, 100, 120):
    print(f"    SABR F=100 a=.2 b=.5... K={Kh}: {sabr_implied_vol(100,Kh,1,2.0,0.5,-0.3,0.4):.2%}")

h("M08 — Stratégies (S=100, w=5 %, T=3 mois, r=3 %, vol 20 %)")
for n in ["long_call", "bull_call_spread", "bear_put_spread", "long_straddle", "short_strangle", "long_call_butterfly",
          "iron_condor_short", "collar", "risk_reversal_long", "jade_lizard", "broken_wing_butterfly", "zebra_call", "long_box", "conversion",
          "calendar_call_spread", "covered_call", "protective_put", "call_ratio_backspread", "put_1x2_spread", "seagull_bullish", "christmas_tree_call", "batman", "big_lizard", "twisted_sister"]:
    print(" ", CATALOG[n](S0=100, w=0.05, T=0.25, r=0.03, sigma=0.2).summary())
