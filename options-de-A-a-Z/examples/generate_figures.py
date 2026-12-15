"""Génère toutes les figures du cours dans figures/.  Lancer : python examples/generate_figures.py"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from optionslab.black_scholes import bs_price
from optionslab import greeks as G
from optionslab.binomial import crr_price
from optionslab.monte_carlo import mc_european, gbm_paths
from optionslab.strategies import CATALOG
from optionslab.hedging import hedge_pnl_distribution, simulate_delta_hedge
from optionslab.volatility import svi_raw
from optionslab import exotics as X
from optionslab.risk import Book, Position

OUT = os.path.join(os.path.dirname(__file__), "..", "figures")
os.makedirs(OUT, exist_ok=True)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "figure.dpi": 130, "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 2, "legend.frameon": False, "axes.titleweight": "bold", "axes.titlesize": 11,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("  ", name)


S = np.linspace(50, 150, 401)

# 01 — payoffs des 4 positions de base
fig, axs = plt.subplots(2, 2, figsize=(9, 6), sharex=True)
K, prem = 100, 8
for ax, (t, y, col) in zip(axs.flat, [
        ("Achat de call (long call)", np.maximum(S - K, 0) - prem, C[0]),
        ("Vente de call (short call)", -np.maximum(S - K, 0) + prem, C[1]),
        ("Achat de put (long put)", np.maximum(K - S, 0) - prem, C[0]),
        ("Vente de put (short put)", -np.maximum(K - S, 0) + prem, C[1])]):
    ax.plot(S, y, color=col); ax.axhline(0, color=INK2, lw=0.8); ax.axvline(K, color=INK2, lw=0.8, ls=":")
    ax.set_title(t); ax.set_ylim(-45, 45)
axs[1, 0].set_xlabel("Spot à l'échéance S_T"); axs[1, 1].set_xlabel("Spot à l'échéance S_T")
axs[0, 0].set_ylabel("P&L"); axs[1, 0].set_ylabel("P&L")
fig.suptitle("Les 4 positions de base : K = 100, prime = 8", fontweight="bold")
save(fig, "01_payoffs_base.png")

# 02 — valeur temps : prix BS vs valeur intrinsèque
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, T in enumerate([1.0, 0.25, 0.02]):
    ax.plot(S, bs_price(S, 100, T, 0.03, 0.2), color=C[i], label=f"Call, T = {T} an")
ax.plot(S, np.maximum(S - 100, 0), color=INK, lw=1.2, ls="--", label="Valeur intrinsèque")
ax.set_xlabel("Spot S"); ax.set_ylabel("Prix du call"); ax.legend()
ax.set_title("Valeur temps = prix - valeur intrinsèque : maximale à la monnaie")
save(fig, "02_valeur_temps.png")

# 03 — grecques vs spot pour 3 maturités
fig, axs = plt.subplots(2, 2, figsize=(10, 7))
for i, T in enumerate([1.0, 0.25, 0.04]):
    lab = f"T = {T} an"
    axs[0, 0].plot(S, G.delta(S, 100, T, 0.03, 0.2), color=C[i], label=lab)
    axs[0, 1].plot(S, G.gamma(S, 100, T, 0.03, 0.2), color=C[i], label=lab)
    axs[1, 0].plot(S, G.vega(S, 100, T, 0.03, 0.2), color=C[i], label=lab)
    axs[1, 1].plot(S, G.theta(S, 100, T, 0.03, 0.2), color=C[i], label=lab)
for ax, t in zip(axs.flat, ["Delta du call", "Gamma", "Vega (par point de vol)", "Theta du call (par jour)"]):
    ax.set_title(t); ax.set_xlabel("Spot S"); ax.axvline(100, color=INK2, lw=0.8, ls=":")
axs[0, 0].legend()
fig.suptitle("Grecques d'un call K = 100, vol 20 % : le gamma se concentre près du strike quand T diminue", fontweight="bold")
save(fig, "03_grecques.png")

# 04 — convergence de l'arbre binomial
fig, ax = plt.subplots(figsize=(8, 4.2))
ns = np.arange(10, 301, 2)
ax.plot(ns, [crr_price(100, 100, 1, 0.05, 0.2, steps=n) for n in ns], color=C[0], lw=1.2, label="CRR européen")
ax.axhline(bs_price(100, 100, 1, 0.05, 0.2), color=C[1], ls="--", label="Black-Scholes")
ax.set_xlabel("Nombre de pas N"); ax.set_ylabel("Prix"); ax.legend()
ax.set_title("L'arbre binomial converge vers Black-Scholes (en oscillant, erreur ~ 1/N)")
save(fig, "04_binomial_convergence.png")

# 05 — Monte-Carlo : convergence 1/sqrt(M)
fig, ax = plt.subplots(figsize=(8, 4.2))
Ms = np.array([500, 1000, 2000, 5000, 10000, 20000, 50000, 100000])
est = [mc_european(100, 100, 1, 0.05, 0.2, n_paths=m, control_variate=False, seed=3) for m in Ms]
ax.errorbar(Ms, [e[0] for e in est], yerr=[1.96 * e[1] for e in est], color=C[0], marker="o", ms=5, capsize=3, label="MC ± 1.96 erreur std")
ax.axhline(bs_price(100, 100, 1, 0.05, 0.2), color=C[1], ls="--", label="Black-Scholes")
ax.set_xscale("log"); ax.set_xlabel("Nombre de trajectoires M (échelle log)"); ax.set_ylabel("Prix"); ax.legend()
ax.set_title("Monte-Carlo : l'intervalle de confiance se resserre en 1/sqrt(M)")
save(fig, "05_mc_convergence.png")

# 06 — smile et skew (SVI)
fig, ax = plt.subplots(figsize=(8, 4.2))
k = np.linspace(-0.4, 0.4, 200)
for i, (T, p, lab) in enumerate([(0.1, (0.003, 0.08, -0.7, 0.02, 0.06), "1 mois"),
                                 (0.5, (0.015, 0.12, -0.6, 0.03, 0.12), "6 mois"),
                                 (2.0, (0.07, 0.15, -0.5, 0.05, 0.25), "2 ans")]):
    ax.plot(100 * np.exp(k), 100 * np.sqrt(svi_raw(k, *p) / T), color=C[i], label=lab)
ax.set_xlabel("Strike (en % du forward)"); ax.set_ylabel("Vol implicite (%)"); ax.legend()
ax.set_title("Skew equity : les puts OTM (strikes bas) ont une vol implicite plus élevée")
save(fig, "06_smile_skew.png")

# 07 — 9 stratégies populaires
names = ["bull_call_spread", "bear_put_spread", "long_straddle", "short_strangle", "long_call_butterfly",
         "iron_condor_short", "collar", "risk_reversal_long", "call_ratio_backspread"]
fig, axs = plt.subplots(3, 3, figsize=(11, 9))
for ax, n in zip(axs.flat, names):
    st = CATALOG[n](S0=100, w=0.07, T=0.25, r=0.02, sigma=0.22)
    ax.plot(S, st.pnl_at_expiry(S), color=C[0], label="À l'échéance")
    ax.plot(S, st.pnl(S, t=0.0), color=C[1], lw=1.4, label="Aujourd'hui (T = 3 mois)")
    ax.axhline(0, color=INK2, lw=0.8); ax.set_title(st.name, fontsize=10)
axs[0, 0].legend(fontsize=8)
fig.suptitle("P&L des stratégies classiques (spot 100, écart de strikes 7 %, vol 22 %)", fontweight="bold")
save(fig, "07_strategies_classiques.png")

# 08 — stratégies rares
names = ["jade_lizard", "twisted_sister", "big_lizard", "broken_wing_butterfly", "christmas_tree_call",
         "zebra_call", "batman", "put_1x2_spread", "double_diagonal"]
fig, axs = plt.subplots(3, 3, figsize=(11, 9))
for ax, n in zip(axs.flat, names):
    st = CATALOG[n](S0=100, w=0.07, T=0.25, r=0.02, sigma=0.22)
    if n == "double_diagonal":
        ax.plot(S, st.pnl(S, t=0.25), color=C[0], label="À l'échéance courte")
    else:
        ax.plot(S, st.pnl_at_expiry(S), color=C[0], label="À l'échéance")
    ax.plot(S, st.pnl(S, t=0.0), color=C[1], lw=1.4, label="Aujourd'hui")
    ax.axhline(0, color=INK2, lw=0.8); ax.set_title(st.name, fontsize=10)
axs[0, 0].legend(fontsize=8)
fig.suptitle("Stratégies rares et atypiques", fontweight="bold")
save(fig, "08_strategies_rares.png")

# 09 — P&L du delta-hedge : vol réalisée vs implicite
fig, ax = plt.subplots(figsize=(8, 4.5))
bins = np.linspace(-6, 10, 60)
for i, (sr, lab) in enumerate([(0.15, "vol réalisée 15 %"), (0.20, "vol réalisée 20 %"), (0.25, "vol réalisée 25 %")]):
    d = hedge_pnl_distribution(n_sims=1500, sigma_implied=0.2, sigma_realized=sr, n_rebal=63, seed=i)
    ax.hist(d["pnls"], bins=bins, alpha=0.55, color=C[i], label=f"{lab} (moyenne {d['mean']:+.2f})")
ax.axvline(0, color=INK, lw=0.8)
ax.set_xlabel("P&L final d'un call ATM 3 mois acheté à 20 % de vol et couvert en delta"); ax.set_ylabel("Nombre de scénarios")
ax.legend(); ax.set_title("Long gamma : on gagne si la vol réalisée dépasse la vol implicite payée")
save(fig, "09_delta_hedge_pnl.png")

# 10 — erreur de couverture discrète
fig, ax = plt.subplots(figsize=(8, 4.2))
freqs = [4, 8, 16, 32, 63, 126, 252]
stds = [hedge_pnl_distribution(n_sims=800, sigma_implied=0.2, sigma_realized=0.2, n_rebal=f, T=0.25, seed=7)["std"] for f in freqs]
ax.plot(freqs, stds, color=C[0], marker="o", ms=6, label="Écart-type simulé")
ax.plot(freqs, stds[0] * np.sqrt(freqs[0] / np.array(freqs)), color=C[1], ls="--", label="Pente théorique 1/sqrt(n)")
ax.set_xscale("log"); ax.set_xlabel("Nombre de rebalancements sur 3 mois"); ax.set_ylabel("Écart-type du P&L de couverture")
ax.legend(); ax.set_title("Couvrir plus souvent réduit l'erreur... en 1/sqrt(n) seulement")
save(fig, "10_erreur_couverture.png")

# 11 — Pin risk : delta d'un call court à l'approche du strike
fig, axs = plt.subplots(1, 2, figsize=(10, 4))
Sn = np.linspace(95, 105, 300)
for i, days in enumerate([20, 5, 1, 0.25]):
    T = days / 365
    axs[0].plot(Sn, G.delta(Sn, 100, T, 0.0, 0.2), color=C[i], label=f"{days} j")
    axs[1].plot(Sn, G.gamma(Sn, 100, T, 0.0, 0.2), color=C[i], label=f"{days} j")
axs[0].set_title("Delta d'un call K = 100 avant l'échéance"); axs[1].set_title("Gamma : il explose au strike")
for a in axs: a.set_xlabel("Spot"); a.axvline(100, color=INK2, ls=":", lw=0.8)
axs[0].legend(title="Jours restants")
save(fig, "11_pin_risk.png")

# 12 — barrière : prix d'un down-and-out call vs spot
fig, ax = plt.subplots(figsize=(8, 4.2))
Sb = np.linspace(81, 140, 300)
ax.plot(Sb, [bs_price(s, 100, 0.5, 0.03, 0.25) for s in Sb], color=C[0], label="Call vanille")
ax.plot(Sb, [X.barrier_price(s, 100, 80, 0.5, 0.03, 0.25, 0, "call", "down-and-out") for s in Sb], color=C[1], label="Down-and-out call, H = 80")
ax.plot(Sb, [X.barrier_price(s, 100, 120, 0.5, 0.03, 0.25, 0, "call", "up-and-out") for s in np.minimum(Sb, 119.9)], color=C[2], label="Up-and-out call, H = 120")
ax.set_xlabel("Spot"); ax.set_ylabel("Prix"); ax.legend()
ax.set_title("Barrières : l'up-and-out a un delta NÉGATIF près de la barrière")
save(fig, "12_barrieres.png")

# 13 — digitale vs call spread
fig, ax = plt.subplots(figsize=(8, 4.2))
for i, days in enumerate([60, 10, 2]):
    T = days / 365
    ax.plot(Sn, 100 * X.digital_cash(Sn, 100, T, 0.0, 0.2), color=C[i], label=f"{days} jours")
ax.set_xlabel("Spot"); ax.set_ylabel("Prix d'une digitale qui paie 100"); ax.legend()
ax.set_title("Digitale : la pente (delta) devient infinie au strike à l'échéance")
save(fig, "13_digitale.png")

# 14 — trajectoires GBM
fig, ax = plt.subplots(figsize=(8, 4.2))
p = gbm_paths(100, 1, 0.03, 0.2, steps=252, n_paths=8, antithetic=False, seed=5)
for i in range(8):
    ax.plot(np.linspace(0, 1, 253), p[i], color=C[i], lw=1.1)
ax.set_xlabel("Temps (années)"); ax.set_ylabel("Spot")
ax.set_title("8 trajectoires d'un mouvement brownien géométrique (vol 20 %)")
save(fig, "14_gbm_paths.png")

# 15 — matrice de scénarios d'un book
b = Book([Position("put", -20, 90, 0.25, 0.26), Position("put", 10, 100, 0.25, 0.21)], S=100)
M, sm, vm = b.scenario_matrix(spot_moves=(-0.4, -0.3, -0.2, -0.1, -0.05, 0, 0.05, 0.1), vol_moves=(-0.05, 0, 0.05, 0.1, 0.2))
fig, ax = plt.subplots(figsize=(8.5, 3.8))
lim = np.abs(M).max()
im = ax.imshow(M, cmap="RdBu", vmin=-lim, vmax=lim, aspect="auto")
ax.set_xticks(range(len(sm)), [f"{100*s:+.0f} %" for s in sm]); ax.set_yticks(range(len(vm)), [f"{100*v:+.0f} pts" for v in vm])
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, f"{M[i,j]:,.0f}".replace(",", " "), ha="center", va="center", fontsize=8, color=INK)
ax.set_xlabel("Choc de spot"); ax.set_ylabel("Choc de vol"); ax.grid(False)
ax.set_title("Matrice de scénarios d'un put spread 1x2 vendu : le risque caché du krach")
fig.colorbar(im, ax=ax, label="P&L")
save(fig, "15_matrice_scenarios.png")

# 16 — trajectoire de couverture (étude de cas)
res = simulate_delta_hedge(S0=100, K=100, T=30/365, sigma_implied=0.2, sigma_realized=0.2, n_rebal=30, position=-1, seed=11)
path = res["path"]; days = np.arange(31)
deltas = [G.delta(path[i], 100, max((30 - i) / 365, 1e-6), 0.0, 0.2) for i in range(31)]
fig, ax1 = plt.subplots(figsize=(8, 4.2))
ax1.plot(days, path, color=C[0], label="Spot"); ax1.axhline(100, color=INK2, ls=":", lw=0.8)
ax1.set_xlabel("Jour"); ax1.set_ylabel("Spot")
ax2 = ax1.twinx(); ax2.plot(days, deltas, color=C[1], lw=1.4, label="Delta du call (actions détenues / contrat)")
ax2.set_ylabel("Delta"); ax2.grid(False); ax2.spines["right"].set_visible(True)
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left")
ax1.set_title("Vendeur d'un call 1 mois : le hedge suit le spot (acheter haut, vendre bas)")
save(fig, "16_cas_hedge_trajectoire.png")
print("Figures générées dans", os.path.abspath(OUT))
