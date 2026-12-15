# 03 — Backtesting sans illusion de rentabilité

## Le piège temporel

Le futur ne peut pas servir au passé. Si un signal est construit avec le cours de clôture de lundi, il n'est pas permis de supposer automatiquement un achat au même cours.

```mermaid
sequenceDiagram
    participant D as Données
    participant S as Signal
    participant E as Exécution
    participant P as Portefeuille
    D->>S: Clôture t connue
    S->>E: Poids cible t
    D->>E: Clôture t+1
    E->>P: Fill et coûts
    D->>P: Variation jusqu'à t+2
    P->>P: P&L net
```

Dans quantlab : décision close t, fill close t+1, premier rendement de la nouvelle position t+1 → t+2. Dans northstar : le simulateur OHLCV de base exécute à l'ouverture suivante. Ne pas comparer des résultats sans aligner les conventions.

Exemple sans frais : cours 100, 200, 300, 450; capital 100, poids cible 1 chaque jour. Capital : 100, 100, 150, 225. Le doublement initial ne profite pas à la stratégie puisqu'elle n'a pas encore acheté.

## Comptabilité et frais

```mermaid
flowchart TD
    A["Cash + valeur des positions précédentes"] --> B["Variation des prix"]
    B --> C["Déduire coût d'emprunt"]
    C --> D["Capital avant réallocation"]
    D --> E["Calculer positions cibles après frais"]
    E --> F["Déduire commissions et slippage"]
    F --> G["Cash + positions = equity finale"]
```

Dans le moteur quantlab, le coût d'une réallocation est proportionnel au montant absolu négocié. La résolution par dichotomie assure cohérence entre capital net et poids. Exemple à prix constant : capital 100, cible 100%, frais 1%, sans slippage. Le montant investi est 100/1,01 ≈ 99,0099, coût 0,9901. Les positions peuvent dériver quand la cible ne change pas; la limite brute est contrôlée aux observations.

## Validation chronologique

![Découpage chronologique](figures/validation.svg)

Le train sert à construire; la validation sert à choisir; le test final sert à évaluer une configuration gelée. Le holdout de quantlab coupe la série 70/30, repart de cash et utilise un historique pour les features. Il ne réalise pas à lui seul une sélection imbriquée. La réutilisation du même holdout sur 18 stratégies introduit une sélection multiple.

Tests nécessaires : causalité (préfixe identique malgré ajout de données futures), coûts, exposition, sensibilité paramètres, régimes, données point-in-time, titres disparus, benchmark, stress. Un test unitaire vert signifie que certaines propriétés du code sont vérifiées; pas que la stratégie gagne de l'argent.

## Mesurer les résultats

| Mesure | Interprétation |
|---|---|
| CAGR | Taux composé annualisé; attention à la durée |
| Sharpe | Rendement excédentaire moyen annualisé / volatilité annualisée |
| Sortino | Rendement excédentaire / dispersion à la baisse selon convention |
| Max drawdown | Plus forte baisse depuis un sommet passé |
| Turnover | Montant réalloué relativement au capital |
| VaR / ES | Quantile de perte / perte moyenne dans la queue selon convention |

Exemple : 10% de rendement annualisé excédentaire et 20% de volatilité donnent un Sharpe simplifié de 0,5. Si les coûts enlèvent 4 points de rendement sans modifier la vol, il devient 0,3.

Source code : [backtest.py](../../quantlab/backtest.py), [research.py](../../quantlab/research.py), [risk.py](../../quantlab/risk.py), [northstar validation](../../northstar/validation.py). Les cours originaux et données synthétiques restent séparés de la recherche empirique.

[Suivant : dérivés](04-derivatives.md) · [Sommaire](README.md)
