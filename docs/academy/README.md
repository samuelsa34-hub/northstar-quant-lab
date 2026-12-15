<div align="center">

# NORTHSTAR ACADEMY
### De zéro à la recherche quantitative avancée

**Samuel Saint-Aimé · Independent research portfolio**

</div>

Ce parcours complète les 62 fiches existantes. Il ne faut pas lire le code entier d'un coup : chaque étape donne une intuition, une formule, un exemple chiffré, le module correspondant, puis un exercice. Toutes les valeurs proposées sont pédagogiques. Les exemples synthétiques ne démontrent pas un avantage de trading.

## Plan d'apprentissage

| Niveau | Chapitre | À savoir faire à la fin |
|---|---|---|
| 1 | [Démarrer sur Mac](00-start.md) | Installer et lancer la GUI, retrouver les résultats |
| 1 | [Fondations](01-foundations.md) | Calculer rendement, P&L, volatilité, exposition, drawdown |
| 2 | [Stratégies](02-strategies.md) | Transformer une hypothèse économique en signal et poids |
| 2 | [Backtesting](03-backtesting.md) | Comprendre un fill, les coûts et le hors-échantillon |
| 3 | [Dérivés et pricing](04-derivatives.md) | Comprendre payoff, prix, Greeks, taux, crédit et exotiques |
| 3 | [Risque et portefeuille](05-risk.md) | Distinguer risque individuel, corrélation et concentration |
| 4 | [Mathématiques avancées](06-mathematics.md) | Relier huit modèles à un problème de marché |
| 4 | [Architecture et agents](07-architecture.md) | Suivre les données jusqu'au contrôle et au paper trading |
| 5 | [Ateliers corrigés](08-workshops.md) | Calculer à la main et reproduire avec Python |
| Référence | [Glossaire](09-glossary.md) | Retrouver les définitions et unités |
| Référence | [Atlas des modèles et stratégies](10-atlas.md) | Naviguer vers les 24 signaux, 25 structures, 13 modèles et 8 études |

## Carte du projet

```mermaid
flowchart TD
    A["Comprendre les instruments"] --> B["Construire un signal"]
    B --> C["Allouer les positions"]
    C --> D["Backtest avec coûts"]
    A --> E["Valoriser les dérivés"]
    E --> F["Mesurer les risques"]
    D --> F
    F --> G["Validation chronologique"]
    G --> H["Recherche et revue des agents"]
    H --> I["Paper trading contrôlé"]
    I --> J["Revue humaine : aucune activation live incluse"]
```

## Les trois bibliothèques

| Bibliothèque | Rôle |
|---|---|
| [northstar](../../northstar/) | OHLCV, portefeuille, options replay, paper, orchestration |
| [quantlab](../../quantlab/) | Terminal graphique, backtests de clôture et 62 cours |
| [research_math](../../research_math/) | Huit expériences de mathématiques financières |

Sources de référence : [Kakushadze et Serur, 151 Trading Strategies](https://ssrn.com/abstract=3247865), John C. Hull, *Options, Futures, and Other Derivatives*, et les articles cités dans [ADVANCED_MATH](../ADVANCED_MATH.md). Les explications, schémas et exercices sont originaux; aucun livre n'est redistribué.

Commence par [00 — Démarrage](00-start.md). Pour le PDF et les présentations générés par CI, consulte [Actions](https://github.com/samuelsa34-hub/northstar-quant-lab/actions).

## Extension macro et microéconomie

- [20 stratégies rares et leur contexte économique](11-rare-macro-micro.md)
- [Laboratoire Fed, CPI, earnings : étude événementielle](12-event-lab.md)
