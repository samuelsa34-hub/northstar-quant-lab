# Module 00 — Python pour les options : tout ce qu'il faut savoir

> **Objectif** : maîtriser les outils Python utilisés dans le cours et sur les desks quant : NumPy (vectorisation), SciPy (loi normale, optimisation, intégration), Matplotlib (graphiques), et la structure de la librairie `optionslab`.

---

## 1. Installation

```bash
git clone https://github.com/samuelsa34-hub/northstar-quant-lab.git
cd northstar-quant-lab/options-de-A-a-Z
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                                      # 22 tests doivent passer
python examples/numeric_examples.py                      # tous les chiffres du cours
python examples/generate_figures.py                      # toutes les figures
```

## 2. Les 6 briques Python indispensables

### 2.1 NumPy : vectoriser (ne jamais boucler sur des prix)

```python
import numpy as np
S = np.linspace(50, 150, 101)            # 101 spots d'un coup
payoff = np.maximum(S - 100, 0)          # payoff d'un call sur toute la grille
```
Une fonction écrite avec des opérations NumPy marche **à la fois** sur un nombre et sur un tableau : `bs_price(S_array, ...)` renvoie un tableau de prix. C'est 100× plus rapide qu'une boucle `for`.

### 2.2 SciPy : la loi normale

```python
from scipy.stats import norm
norm.cdf(0.25)   # N(d1) = 0.5987
norm.pdf(0.25)   # n(d1) = 0.3867
norm.ppf(0.99)   # quantile 99 % = 2.326 (VaR)
```

### 2.3 SciPy : résoudre une équation (vol implicite)

```python
from scipy.optimize import brentq
from optionslab.black_scholes import bs_price
iv = brentq(lambda s: bs_price(100, 100, 1, 0.03, s) - 10.0, 1e-6, 5)   # 0.2152
```

### 2.4 SciPy : optimiser (calibration)

```python
from scipy.optimize import minimize
# minimise la somme des carrés des écarts modèle - marché (SVI, Heston, SABR)
```

### 2.5 Aléatoire reproductible (Monte-Carlo)

```python
rng = np.random.default_rng(seed=42)     # générateur moderne, reproductible
Z = rng.standard_normal((100_000, 252))  # 100 000 trajectoires x 252 jours
```

### 2.6 Matplotlib : visualiser un payoff

```python
import matplotlib.pyplot as plt
from optionslab.strategies import CATALOG
s = CATALOG["iron_condor_short"](S0=100, w=0.05, T=0.25)
S = np.linspace(80, 120, 400)
plt.plot(S, s.pnl_at_expiry(S), label="Échéance")
plt.plot(S, s.pnl(S, t=0), label="Aujourd'hui")
plt.axhline(0, color="grey"); plt.legend(); plt.show()
```

## 3. Architecture de `optionslab`

```
optionslab/
├── black_scholes.py     prix BSM, Black-76, Garman-Kohlhagen, parité, forward
├── greeks.py            delta ... charm, speed, grecques numériques (bump & reprice)
├── implied_vol.py       Newton + Brent, Brenner-Subrahmanyam, bornes d'arbitrage
├── binomial.py          CRR européen/américain, arbre complet, trinomial
├── monte_carlo.py       GBM, multi-actifs (Cholesky), contrôle, asiatiques, Longstaff-Schwartz
├── finite_difference.py Crank-Nicolson européen/américain
├── strategies.py        Leg, Strategy, CATALOG (60+ stratégies dont RARE)
├── volatility.py        estimateurs historiques, EWMA, GARCH, SVI, Breeden-Litzenberger
├── hedging.py           simulation de delta-hedge, distribution du P&L, point mort gamma/theta
├── exotics.py           digitales, barrières, lookbacks, Margrabe, quanto, chooser, autocall, worst-of, cliquet, Himalaya, Napoléon
├── vol_derivatives.py   variance swap (réplication), VIX, vol swap
├── models.py            Merton, Heston, SABR, Dupire
└── risk.py              Book : grecques agrégées, matrice de scénarios, P&L explain, VaR
```

## 4. Recettes rapides

```python
from optionslab import bs_price, all_greeks, implied_vol
bs_price(100, 100, 1, 0.03, 0.2)                     # 9.4134
all_greeks(100, 100, 1, 0.03, 0.2, option="put")     # dict de grecques
implied_vol(6.0, 100, 100, 1, 0.03, option="put")    # vol implicite d'un put

from optionslab.binomial import crr_price
crr_price(100, 100, 1, 0.05, 0.2, steps=500, option="put", american=True)   # 6.0888

from optionslab.hedging import hedge_pnl_distribution
hedge_pnl_distribution(sigma_implied=0.2, sigma_realized=0.25)["mean"]     # ≈ +1.0

from optionslab.exotics import mc_autocall
mc_autocall(T=5, sigma=0.25, coupon=0.08, pdi_barrier=0.6)

from optionslab.risk import Book, Position
Book([Position("call", 10, 100, 0.5, 0.2)], S=100).scenario_matrix()
```

## 5. Bonnes pratiques de code quant

1. **Unités explicites** : vol en décimal (0,20), temps en années, vega par point, theta par jour. Documenter chaque convention.
2. **Tester des propriétés financières**, pas des chiffres au hasard : parité, convergence binomiale → BS, in + out = vanille, EDP satisfaite (voir `tests/`).
3. **Graines aléatoires** fixées pour la reproductibilité ; mêmes nombres aléatoires pour les grecques MC.
4. **Gérer les cas limites** : $T \to 0$, $\sigma \to 0$, prix hors bornes d'arbitrage.
5. **Vectoriser**, puis profiler ; descendre en C/Numba seulement pour les boucles critiques.

## 6. Exercices Python (corrigés dans le code)

1. Tracer le prix d'un put en fonction de la vol (5 % → 80 %) : vérifier la monotonie.
2. Retrouver numériquement le delta d'un call par différences finies et le comparer à $N(d_1)$.
3. Faire converger CRR vers BS et tracer l'erreur en fonction de $N$.
4. Simuler 10 000 delta-hedges avec 5 bp de frais et comparer les P&L avec et sans frais.
5. Calibrer SVI sur 15 vols implicites et vérifier $g(k) \ge 0$.
6. Pricer un autocall worst-of sur 3 actifs et tracer son prix en fonction de la corrélation.
