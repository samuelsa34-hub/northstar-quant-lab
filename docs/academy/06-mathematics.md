# 06 — Les huit recherches mathématiques avancées

Ces exemples donnent l'intuition des modèles. Les dérivations et références académiques détaillées sont dans [ADVANCED_MATH](../ADVANCED_MATH.md); les résultats dans [NUMERICAL_RESULTS](../NUMERICAL_RESULTS.md). Toutes les données des expériences sont synthétiques.

## 1. Transport optimal martingale

Deux distributions risque-neutres à deux dates ne déterminent pas le chemin conjoint. On choisit une matrice π de probabilités de transition dont les lignes/colonnes correspondent aux marges. La contrainte E[Y|X]=X impose une martingale sur états normalisés. On minimise et maximise E[g(X,Y)] par programmation linéaire.

```mermaid
flowchart LR
    A["Distribution à t1"] --> C["Couplages admissibles"]
    B["Distribution à t2"] --> C
    C --> D["Marges + martingale"]
    D --> E["Minimiser le payoff"]
    D --> F["Maximiser le payoff"]
    E --> G["Fourchette de prix"]
    F --> G
```

L'exemple forward-start du dépôt donne 9,375 à 13,125 sans actualisation : pas un prix unique. La distribution de marché devrait être estimée à partir d'options liquides sans arbitrage. [transport.py](../../research_math/transport.py).

## 2. Rough volatility et Hurst

Pour un mouvement brownien fractionnaire, E[(B_H(t+h)-B_H(t))²]=h^(2H). En prenant les logarithmes, la pente théorique est 2H. H=0,1 implique pente 0,2; H=0,5 pente 1. Une faible valeur décrit une irrégularité à petite échelle. Estimation sur séries simulées seulement, pas de pricer rough Bergomi.

![Pentes log-log théoriques](figures/rough.svg)

[rough.py](../../research_math/rough.py).

## 3. Signatures de chemins

Deux trajectoires allant de 0 à 0 peuvent avoir des variations différentes. Niveau 1 = somme des incréments; niveau 2 = intégrales itérées, calculées sur segments. Pour le chemin lead-lag construit dans le code, la différence des deux composantes antisymétriques vaut somme des carrés des variations.

Chemin A : 0→1→0, variation quadratique 2. B : 0→2→0, variation quadratique 8. Même résultat terminal, information de chemin différente. Ce n'est pas un prédicteur de rendement dans cette implémentation. [signatures.py](../../research_math/signatures.py).

## 4. Hawkes

Un événement augmente temporairement l'intensité des événements suivants. λ(t)=μ+Σ α exp(-β(t-ti)), pour ti<t. Le ratio α/β mesure le branchement; pour α/β<1, intensité stationnaire μ/(1-α/β). Avec μ=0,8 et ratio 0,6, l'intensité théorique est 2.

![Auto-excitation après événements](figures/hawkes.svg)

L'exemple simule des événements, pas un carnet réel; intensité ne veut pas dire direction du prix. [hawkes.py](../../research_math/hawkes.py).

## 5. Exécution optimale

Minimiser coût temporaire + pénalité de risque. Pour x_k actions restantes et v_k actions vendues : J=η/Δt Σv_k² + λσ²Δt Σx_k². λ=0 donne TWAP dans ce modèle; λ plus grand accélère généralement l'exécution. En pratique les volumes, spreads et impacts sont incertains.

![Profils de liquidation illustratifs](figures/execution.svg)

[execution.py](../../research_math/execution.py).

## 6. Market making

Le market maker doit gérer son inventaire autant que le spread. Dans l'approximation Avellaneda-Stoikov, prix de réservation = mid - qγσ²τ. Si q=+5, γ=0,1, σ=2, τ=1, centre=98 pour mid=100; le prix de réservation descend pour favoriser les ventes. Les quotes théoriques peuvent croiser le mid; le simulateur les borne pour représenter des fills passifs. Sans adverse selection ni priorité de file, ce modèle n'est pas déployable.

[market_making.py](../../research_math/market_making.py).

## 7. Matrices aléatoires

Les corrélations estimées contiennent du bruit. La borne supérieure de Marčenko-Pastur idéale est (1+sqrt(N/(T-1)))²; le code remplace les petites valeurs propres de la corrélation par leur moyenne puis normalise. Pour N=30, T=80, borne ≈2,612. Comparer variance hors échantillon de portefeuilles sur données générées. Pas une garantie de réduction du risque réel.

```mermaid
flowchart LR
    A["Rendements historiques"] --> B["Corrélation échantillon"]
    B --> C["Décomposition spectrale"]
    C --> D["Filtrer le bulk"]
    D --> E["Reconstruire et normaliser"]
    E --> F["Allocation / test hors échantillon"]
```

[random_matrix.py](../../research_math/random_matrix.py).

## 8. Swap de variance

Un swap de variance échange variance réalisée contre une variance fixe. Sous hypothèses de chemins continus et de strip européen idéal, le strike de variance dépend de l'intégrale des puts OTM et calls OTM pondérés par 1/K². Dans Black à vol 25%, le taux de variance vaut 0,0625; la volatilité correspondante est sqrt(0,0625)=25%. Les ailes de strikes manquantes modifient la réplication. [variance_swap.py](../../research_math/variance_swap.py).

## Reproduire les huit expériences

```bash
mkdir -p outputs
python -m research_math.run --output outputs/math.json
python -m pytest -q tests/test_research_math.py
```

Changer un paramètre à la fois, relever l'effet attendu et comparer avec le résultat. Une simulation confirme une conséquence du modèle; elle ne valide pas ses hypothèses sur les marchés.

[Suivant : architecture et agents](07-architecture.md) · [Sommaire](README.md)
