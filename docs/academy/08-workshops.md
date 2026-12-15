# 08 — Ateliers corrigés

Résoudre chaque exercice avant d'ouvrir la correction. Les cas sont fictifs.

## 1. Rendement composé
100 → 120 → 96. Calculer les deux rendements et le total.
<details><summary>Correction</summary>

+20%, -20%; 1,2 × 0,8 - 1 = -4%. Les pourcentages ne s'additionnent pas directement.

</details>

## 2. Exposition et P&L
Capital 100 000; poids +0,5 et -0,5. Les actifs gagnent 4% et 1%. Calculer brut, net, P&L brut.
<details><summary>Correction</summary>

Brut 100%; net 0%; P&L = 100000 × (0,5 × 0,04 - 0,5 × 0,01) = 1500 avant coûts, à poids initiaux.

</details>

## 3. Coût d'exécution
20 000 de montant négocié, commissions 2 bps, slippage 5 bps.
<details><summary>Correction</summary>

20 000 × 7/10 000 = 14. Ne pas confondre 7 bps et 7%.

</details>

## 4. Chronologie
Clôtures 100, 200, 300, 450; cible long 100% à chaque date. Capital initial 100, aucun coût, fill close suivante.
<details><summary>Correction</summary>

100, 100, 150, 225. La hausse 100→200 précède le fill.

```python
import pandas as pd
from quantlab.backtest import run, Config
p = pd.DataFrame({"A":[100,200,300,450]}, index=pd.date_range("2025-01-01", periods=4))
print(run(p,p*0+1,Config(capital=100,fee_bps=0,slippage_bps=0)).equity)
```

</details>

## 5. Pairs trading
Log-ratio 0,13, moyenne 0,08, écart-type 0,02; calculer z, interpréter selon la règle +2.
<details><summary>Correction</summary>

z=2,5. La règle illustrative ouvre short A / long B si aucune position. Ce n'est pas une recommandation; la relation peut se rompre.

</details>

## 6. Drawdown
Capital 120 puis 90. Quelle perte et quelle hausse pour retrouver le sommet ?
<details><summary>Correction</summary>

-25%; il faut +33,33%.

</details>

## 7. Call
Strike 100, prime 6. Calculer le P&L à 80, 100, 106, 120.
<details><summary>Correction</summary>

-6, -6, 0, +14 par unité. Perte maximale de l'acheteur : 6 hors financement et frais.

</details>

## 8. Straddle
Strike 100, call 6, put 5. Points morts ?
<details><summary>Correction</summary>

89 et 111; P&L=|S_T-100|-11. La perte maximale est 11.

</details>

## 9. Parité et BSM
S=K=100, T=1, r=5%, q=0, vol=20%. Si C=10,4506, trouver P.
<details><summary>Correction</summary>

P=C-S+K exp(-0,05)≈5,5735.

```python
from quantlab.pricing import bsm
print(bsm(100,100,1,.05,.2,"call"),bsm(100,100,1,.05,.2,"put"))
```

</details>

## 10. Couverture delta
Vente d'un call unitaire delta 0,6; combien d'actions pour neutraliser le delta initial ?
<details><summary>Correction</summary>

Acheter 0,6 action par unité (60 actions pour multiplicateur 100). Le delta varie, la couverture n'est pas parfaite.

</details>

## 11. Portefeuille
Deux actifs indépendants, poids égaux, vol 20% et 10%. Vol du portefeuille ?
<details><summary>Correction</summary>

sqrt(0,25×0,04+0,25×0,01)=11,18%.

</details>

## 12. CDS
λ=2% constant, échéance 5 ans, probabilité de survie ?
<details><summary>Correction</summary>

exp(-0,02×5)=90,48%. Ce n'est pas une estimation de défaut d'un émetteur réel.

</details>

## 13. Hawkes
μ=0,8, α=0,6, β=1. Ratio de branchement et intensité stationnaire ?
<details><summary>Correction</summary>

0,6; 0,8/(1-0,6)=2 événements par unité de temps. La réalisation simulée varie.

</details>

## 14. Signature
Calculer la variation quadratique discrète de 0→1→0→3.
<details><summary>Correction</summary>

1²+(-1)²+3²=11.

```python
from research_math.signatures import quadratic_variation
print(quadratic_variation([0,1,0,3]))
```

</details>

## 15. Transport optimal
Les bornes d'un payoff path-dependent sont 9,375 et 13,125. Largeur ? Est-ce une opportunité d'arbitrage certaine ?
<details><summary>Correction</summary>

3,75. Non : une fourchette de valeurs compatibles avec des marges données exprime une incertitude sur le modèle conjoint. Elle n'est pas une opportunité exécutable sans quotes, coûts et hypothèses supplémentaires.

```python
from research_math.transport import demo
z=demo()
print(z["lower"],z["upper"])
```

</details>

## 16. Variance swap
Volatilité de 25%. Quelle variance annualisée ?
<details><summary>Correction</summary>

0,25²=0,0625. Un strike de variance n'est pas un strike de volatilité.

</details>

## 17. Atelier complet : recherche

Choisir un signal dans python -m quantlab list. Écrire pourquoi il pourrait fonctionner et trois conditions d'échec. Exécuter le backtest synthétique, augmenter les coûts, examiner le holdout et expliquer pourquoi ces résultats ne suffisent pas à investir.
<details><summary>Correction / critères</summary>

Le rendu doit contenir l'hypothèse, l'univers, les paramètres, la chronologie, les coûts, le benchmark, les mesures train/test, les limites et une décision de recherche (rejet, révision ou test empirique futur). Il ne doit pas sélectionner le meilleur des 18 résultats puis appeler ce même holdout une preuve hors échantillon.

</details>

## 18. Atelier agents

Exécuter le desk sans clé et expliquer pourquoi le rapport est bloqué.
<details><summary>Correction</summary>

Les avis mock peuvent s'abstenir, les données synthétiques ne sont pas recevables pour promotion, et Risk/Audit disposent de veto. Un contrôle bloquant est un résultat valide, pas une erreur à contourner.

</details>

[Glossaire](09-glossary.md) · [Sommaire](README.md)
