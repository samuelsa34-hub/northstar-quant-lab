# 10 — Atlas des stratégies et modèles

Les noms correspondent aux fiches et registres de Northstar. Les méthodes ci-dessous sont des implémentations éducatives, pas 70 stratégies rentables.

## Signaux et allocation — 24 fiches

| Méthode | Question | Données |
|---|---|---|
| Price momentum | Quels titres ont le mieux progressé ? | Prix |
| Low volatility | Quels titres ont le moins varié ? | Prix |
| Residual momentum | Que reste-t-il après retrait d'un facteur marché ? | Prix |
| Multifactor momentum/low vol | Combiner force et faible risque ? | Prix |
| Single MA | Prix au-dessus de sa moyenne ? | Prix |
| Two MA | Tendance rapide au-dessus de la lente ? | Prix |
| Three MA | Trois horizons alignés ? | Prix |
| Donchian breakout | Nouveau haut historique glissant ? | Prix |
| Sector rotation | Secteurs forts avec filtre de tendance ? | Prix ETF |
| Time-series momentum | Tendance propre à chaque instrument ? | Prix |
| Inverse volatility | Réduire les poids des plus volatils ? | Prix |
| Dual momentum | Force relative et absolue ? | Prix |
| Mean reversion | Écarts relatifs temporaires ? | Prix |
| Pairs trading | Ratio d'une paire inhabituel ? | Prix |
| Cluster mean reversion | Écart au groupe ? | Prix, groupes réels à fournir |
| Bollinger reversal | Écart négatif à la moyenne ? | Prix |
| KNN walk-forward | Situations passées similaires ? | Prix |
| Volatility targeting | Réduire exposition en période volatile ? | Prix |
| Value | Valeur comptable relative au prix ? | Fondamentaux point-in-time |
| Earnings momentum | Surprises de résultats persistantes ? | SUE point-in-time |
| Implied volatility signal | Variation du skew call/put informative ? | IV comparables |
| Weighted regression | Résidus après retrait d'expositions ? | Expositions |
| Carry | Portage relatif ? | Carry observable |
| Carry momentum | Portage et tendance combinés ? | Carry + prix |

Les 18 premières figurent dans le registre des démos sur prix seuls. Les autres demandent des données supplémentaires. [Fiches détaillées](../../quantlab/courses.py) · [Code](../../quantlab/strategies/).

## Structures d'options — 25

| Structure | Idée | Risque principal |
|---|---|---|
| Long call | Hausse | Prime |
| Long put | Baisse | Prime |
| Covered call | Prime et hausse plafonnée | Baisse action |
| Protective put | Plancher de portefeuille | Coût prime |
| Bull call spread | Hausse bornée | Débit |
| Bear put spread | Baisse bornée | Débit |
| Bull put spread | Stabilité/hausse | Largeur du spread moins crédit |
| Bear call spread | Stabilité/baisse | Largeur du spread moins crédit |
| Long straddle | Grand mouvement | Primes |
| Long strangle | Très grand mouvement | Primes |
| Short straddle | Stabilité | Hausse non bornée |
| Short strangle | Stabilité en intervalle | Hausse non bornée |
| Call butterfly | Stabilité au centre | Débit / structure |
| Put butterfly | Stabilité au centre | Débit / structure |
| Iron condor (credit) | Intervalle | Ailes moins crédit |
| Iron butterfly (credit) | Centre | Ailes moins crédit |
| Collar | Couverture avec plafond | Baisse jusqu'au plancher / prime |
| Synthetic forward | Exposition linéaire | Variation du sous-jacent |
| Risk reversal | Direction + skew | Put vendu |
| Call ratio backspread | Forte hausse | Perte intermédiaire |
| Put ratio backspread | Forte baisse | Perte intermédiaire |
| Box spread | Flux terminal fixe | Financement, exécution, exercice |
| Strap | Volatilité avec biais haussier | Primes |
| Strip | Volatilité avec biais baissier | Primes |
| Call condor | Plateau de payoff | Débit / structure |

Tous les profils sont disponibles dans l'onglet Structures options. [Code et jambes](../../quantlab/pricing/payoffs.py). Il ne s'agit pas de backtests de 25 stratégies historiques d'options.

## Pricing avancé — 13 fiches

| Modèle | Entrée principale | Sortie |
|---|---|---|
| Black-76 | Forward positif, vol lognormale | Prime |
| Bachelier | Forward, vol absolue | Prime |
| Cash digital | Spot, seuil, cash | Prime |
| Asian MC | Fixings | Prime + erreur MC |
| Barrier MC | Barrière, fixings | Prime + erreur MC |
| Lookback MC | Extrêmes de trajectoire | Prime + erreur MC |
| IV surface | Matrice de primes | IV par point |
| Option stress | Chocs spot/vol | P&L théorique |
| Curve bootstrap | Quotes par | Facteurs d'actualisation |
| Swap & DV01 | Courbe, fixe, nominal | PV, sensibilité |
| Black swaption | Taux forward et annuité | Prime |
| CDS & hazard | Hazard, recovery, taux | Spread et survie |
| Delta hedge | Modèle, trajectoires, fréquence | Distribution P&L |

[Fiches détaillées](../../quantlab/hull_lessons.py) · [Code pricing](../../quantlab/pricing/).

## Huit études mathématiques

[Transport optimal](../../research_math/transport.py), [roughness](../../research_math/rough.py), [signatures](../../research_math/signatures.py), [Hawkes](../../research_math/hawkes.py), [exécution](../../research_math/execution.py), [market making](../../research_math/market_making.py), [matrices aléatoires](../../research_math/random_matrix.py), [variance swap](../../research_math/variance_swap.py). Voir [le cours](06-mathematics.md) et [les références](../ADVANCED_MATH.md).

[Sommaire](README.md)
