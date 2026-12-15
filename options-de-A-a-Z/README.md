# Options de A à Z — devenir très bon en options, comme un trader

Cours complet et librairie Python pour maîtriser les options : du payoff d'un call jusqu'au delta-hedging d'un book, aux stratégies rares, aux exotiques et aux produits structurés. Chaque notion est expliquée par le **pourquoi** (intuition → schéma → exemple chiffré → formule → lecture trader → couverture → question d'entretien), chaque formule est implémentée et **testée** en Python.

| | |
|---|---|
| 🌐 **Version HTML interactive** (68 laboratoires, formules et graphiques interactifs) | [`site/`](site/) — en ligne : https://samuelsa34-hub.github.io/northstar-quant-lab/ |
| 📘 **Cours** (18 modules + formulaire + glossaire) | [`cours/`](cours/) |
| 📄 **PDF complet** | [`pdf/Options_de_A_a_Z.pdf`](pdf/Options_de_A_a_Z.pdf) |
| 📊 **Slides PowerPoint** | [`slides/Options_de_A_a_Z.pptx`](slides/Options_de_A_a_Z.pptx) |
| 🐍 **Librairie Python** `optionslab` | [`optionslab/`](optionslab/) |
| ✅ **Tests** (propriétés financières) | [`tests/`](tests/) |
| 📈 **Figures** | [`figures/`](figures/) |
| 🔢 **Exemples chiffrés** | [`examples/`](examples/) |

## Programme

| # | Module | Ce que tu sauras faire |
|---|---|---|
| 00 | [Python pour les options](cours/00_python_pour_les_options.md) | NumPy, SciPy, Monte-Carlo, architecture de la librairie |
| 01 | [Fondamentaux](cours/01_fondamentaux.md) | Long/short call/put, payoffs, moneyness, vocabulaire de desk |
| 02 | [Parité et arbitrage](cours/02_parite_et_arbitrage.md) | Parité call-put, bornes, box, conversion/reversal, exercice anticipé |
| 03 | [Arbre binomial](cours/03_arbre_binomial.md) | Réplication, probabilité risque-neutre, américaines |
| 04 | [Calcul stochastique](cours/04_calcul_stochastique.md) | Brownien, Itô, GBM, le −σ²/2, gamma vs theta |
| 05 | [Black-Scholes-Merton](cours/05_black_scholes.md) | Formule paramètre par paramètre, Black-76, Garman-Kohlhagen |
| 06 | [Les grecques](cours/06_grecques.md) | Delta → charm, P&L explain, couverture de chaque grecque |
| 07 | [La volatilité](cours/07_volatilite.md) | Réalisée/implicite, GARCH, smile, skew, SVI, surface sans arbitrage |
| 08 | [Stratégies classiques long & short](cours/08_strategies_classiques.md) | Spreads, straddles, condors, butterflies, calendaires, seagulls |
| 09 | [Stratégies rares](cours/09_strategies_rares.md) | Jade lizard, twisted sister, broken-wing, Christmas tree, ZEBRA, Batman, jelly roll |
| 10 | [Delta-hedging](cours/10_delta_hedging.md) | P&L gamma/theta, vol réalisée vs implicite, quand re-couvrir, 30 jours de hedge |
| 11 | [Études de cas](cours/11_etudes_de_cas.md) | Pin risk, vol crush, krach, strangle testé, rolls, gap, barrière d'autocall |
| 12 | [Méthodes numériques](cours/12_methodes_numeriques.md) | Monte-Carlo, réduction de variance, Longstaff-Schwartz, Crank-Nicolson |
| 13 | [Exotiques et structurés](cours/13_exotiques_produits_structures.md) | Digitales, barrières, worst-of, quanto, cliquets, autocalls |
| 14 | [Vol comme actif](cours/14_volatilite_classe_actifs.md) | Variance swaps, VIX, vol swaps, dispersion |
| 15 | [Modèles avancés](cours/15_modeles_avances.md) | Dupire, Heston, Merton, SABR, Bachelier |
| 16 | [Risk management d'un desk](cours/16_risk_management_desk.md) | Grecques de book, matrices de scénarios, VaR/ES, limites |
| 17 | [60 questions d'entretien](cours/17_questions_entretien.md) | Préparer un entretien Front Office |
| 18 | [Options listées en pratique](cours/18_options_listees_pratique.md) | Eurex (OESX, OGBL), fiches contrat, exercice et assignation, marges SPAN et Prisma, market making |
| 19 | [Backtests de stratégies](cours/19_backtests_strategies.md) | Put-write, buy-write, collar, strangle : méthode, biais, résultats, indices Cboe |
| 20 | [Options de taux](cours/20_options_de_taux.md) | Bachelier, caps/floors, swaptions, options sur futures Euribor/SOFR et Bund |
| 21 | [Options de change](cours/21_options_de_change.md) | Conventions de delta, ATM DNS, RR/BF, vanna-volga |
| 22 | [Dividendes et repo](cours/22_dividendes_repo.md) | Dividendes discrets, exercice anticipé, dividende implicite, coût d'emprunt |
| 23 | [Matières premières](cours/23_matieres_premieres.md) | Courbes forward, Samuelson, Kirk, options asiatiques (APO) |
| 24 | [Sujets avancés](cours/24_sujets_avances.md) | Convertibles, SLV, couverture vanna-volga, attribution du skew, CVA |
| 25 | [24 exercices corrigés](cours/25_exercices_corriges.md) | Du niveau ★ au ★★★★, indices puis solutions |
| — | [Formulaire](cours/formulaire.md) · [Glossaire FR-EN](cours/glossaire.md) | Tout sur une page |

## Version interactive

Le dossier [`site/`](site/) contient tout le cours en HTML, avec **68 laboratoires interactifs** : chaque formule se calcule avec tes valeurs, chaque graphique réagit, chaque étude de cas se rejoue. Exemples : appliquer « taux +5 points », « taux −5 points » ou « taux +10 % relatif » à n'importe quelle option et voir le P&L décomposé grecque par grecque ; construire et inverser (long ↔ short) n'importe quelle stratégie ; rejouer un delta-hedge jour par jour ; stresser un book ; calculer une marge SPAN ; backtester des stratégies (marché simulé ou ton propre CSV) ; pricer caps, swaptions et smiles FX ; s'entraîner sur des exercices tirés au hasard.

- En ligne (GitHub Pages) : https://samuelsa34-hub.github.io/northstar-quant-lab/
- Hors ligne : ouvrir `site/index.html` dans un navigateur (aucune connexion requise, toutes les librairies sont incluses).
- Reconstruire après modification du cours : `python site/build_site.py` (nécessite pandoc).

## Démarrage rapide

```bash
pip install -r requirements.txt
python -m pytest -q                       # 33 tests
python examples/numeric_examples_ext.py   # chiffres des modules 18 à 25
python examples/numeric_examples.py       # tous les chiffres du cours
python examples/delta_hedge_walkthrough.py
python examples/generate_figures.py
```

```python
from optionslab import bs_price, all_greeks, implied_vol
from optionslab.strategies import CATALOG

bs_price(100, 100, 1, 0.03, 0.20)                       # 9.4134
all_greeks(100, 100, 1, 0.03, 0.20)                     # delta 0.5987, gamma 0.0193, vega 0.3867...
CATALOG["jade_lizard"](S0=100, w=0.05, T=0.25).summary()
```

## Ce que contient `optionslab`

- **Marchés (modules 18-25)** : `rates` (Bachelier, caplets, swaptions, options sur futures de taux), `fx` (conventions de delta, ATM DNS, vanna-volga), `dividends` (arbre CRR à dividendes discrets, dividende implicite), `commodities` (Kirk, Samuelson, APO), `margin` (SPAN, marge type Prisma), `backtest` (marché simulé, import CSV, métriques), `advanced` (convertibles, CVA, SLV, attribution du skew).

- **Pricing** : Black-Scholes-Merton (dividendes), Black-76, Garman-Kohlhagen, CRR et trinomial (américaines), Monte-Carlo (antithétiques, variables de contrôle, Cholesky, Longstaff-Schwartz), Crank-Nicolson.
- **Grecques** : delta, gamma, vega, theta, rho, vanna, volga, charm, speed, cash/dollar gamma, grecques numériques.
- **Volatilité** : vol implicite robuste, close-close, Parkinson, Garman-Klass, Rogers-Satchell, Yang-Zhang, EWMA, GARCH(1,1), SVI + test d'arbitrage, Breeden-Litzenberger, vols forward.
- **Stratégies** : 60+ stratégies (catalogue de Kakushadze & Serur + stratégies rares), payoff, P&L avant échéance, points morts, gain/perte max, grecques.
- **Couverture** : simulation de delta-hedge (frais, fréquence, vol réalisée ≠ implicite), distribution du P&L.
- **Exotiques** : digitales (avec smile), 8 barrières + correction discrète, lookbacks, Margrabe, quanto, chooser, asiatiques, autocalls Athéna/Phoenix, worst-of, basket, cliquet, Himalaya, Napoléon.
- **Vol comme actif** : variance swap par réplication, indice type VIX, vol swap.
- **Modèles** : Merton (sauts), Heston (Fourier), SABR (Hagan), vol locale de Dupire.
- **Risque** : book de positions, grecques agrégées, matrice spot × vol, P&L explain, VaR/ES historique.

## Références

Le cours s'appuie sur trois ouvrages de référence (cités par chapitre dans chaque module ; aucun extrait n'est reproduit) :

- J. Hull, *Options, futures et autres actifs dérivés* (Pearson, éd. française).
- M. Bouzoubaa & A. Osseiran, *Exotic Options and Hybrids: A Guide to Structuring, Pricing and Trading* (Wiley, 2010).
- Z. Kakushadze & J. A. Serur, *151 Trading Strategies* (2018), SSRN 3247865.

Et sur les articles fondateurs : Black & Scholes (1973), Merton (1973, 1976), Cox-Ross-Rubinstein (1979), Breeden-Litzenberger (1978), Dupire (1994), Heston (1993), Hagan et al. (2002), Demeterfi-Derman-Kamal-Zou (1999), Longstaff-Schwartz (2001), Gatheral (2004).

## Avertissement

Contenu pédagogique. Rien ici ne constitue un conseil en investissement. Les options comportent un risque de perte important, pouvant dépasser la mise pour les positions vendeuses.

---

Auteur : **Samuel SAINT-AIMÉ** — MBA Trading et Finance de Marché (ESLSCA Paris), certification Eurex. Licence MIT (code) ; le contenu du cours peut être réutilisé en citant la source.
