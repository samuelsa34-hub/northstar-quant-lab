# Module 01 — Les fondamentaux : qu'est-ce qu'une option ?

> **Objectif** : savoir lire n'importe quelle position d'options (long/short, call/put), dessiner son payoff de tête et parler le vocabulaire d'un desk.
> **Code** : `optionslab/strategies.py` (classe `Leg`) · **Figure** : `figures/01_payoffs_base.png`

---

## 1. Intuition

Une option est un **contrat d'assurance négociable**.

- Le **call** donne le **droit d'acheter** un actif (le *sous-jacent*) à un prix fixé à l'avance (le *strike* $K$), jusqu'à / à une date fixée (l'*échéance* $T$).
- Le **put** donne le **droit de vendre** le sous-jacent au prix $K$.

Le mot important est **droit** : l'acheteur n'est jamais obligé d'exercer. Il exerce seulement si c'est dans son intérêt. Ce droit a un prix, la **prime**, payée au vendeur dès le départ.

D'où l'asymétrie fondamentale :

| | Acheteur (**long**) | Vendeur (**short**, l'émetteur ou *writer*) |
|---|---|---|
| Paie / reçoit | **paie** la prime | **reçoit** la prime |
| Droit / obligation | a le **droit** | a l'**obligation** si l'acheteur exerce |
| Perte maximale | la prime | illimitée (call) ou $K$ − prime (put) |
| Gain maximal | illimité (call) ou $K$ − prime (put) | la prime |
| Exposition à la vol | **long vol** (gagne si ça bouge) | **short vol** (gagne si rien ne bouge) |
| Temps qui passe | lui coûte (theta < 0) | lui rapporte (theta > 0) |

**Pourquoi le vendeur accepte-t-il un risque illimité ?** Parce qu'il est payé pour (la prime), qu'il est le plus souvent un teneur de marché qui **couvre** son risque (module 10), et que, statistiquement, la vol implicite vendue est en moyenne un peu supérieure à la vol réalisée (la *prime de risque de volatilité*).

## 2. Vocabulaire de desk

| Terme | Définition | Exemple |
|---|---|---|
| Sous-jacent | Actif sur lequel porte l'option | Action TotalEnergies, indice CAC 40, EURUSD, future Brent |
| Strike $K$ | Prix d'exercice | 100 € |
| Échéance $T$ | Date de fin de vie, exprimée en **années** dans les formules | 3 mois → $T = 0{,}25$ |
| Prime | Prix de l'option | 4,20 € par action |
| Quotité (multiplicateur) | Nombre d'unités de sous-jacent par contrat | 100 actions (US, Euronext pour les actions), 10 € par point (option CAC 40) |
| Européenne | Exercice **uniquement** à l'échéance | Options sur indices (Euro Stoxx 50, CAC 40) |
| Américaine | Exercice **à tout moment** jusqu'à l'échéance | Options sur actions US |
| Bermudéenne | Exercice à certaines dates seulement | Swaptions callables |
| Règlement physique | Livraison du sous-jacent | Options sur actions |
| Règlement cash | Paiement de la différence | Options sur indices |
| Valeur intrinsèque | Ce que l'option vaudrait si on l'exerçait maintenant | $\max(S-K,0)$ pour un call |
| Valeur temps | Prime − valeur intrinsèque | Toujours ≥ 0 pour une européenne sans dividende |

### Moneyness (« où est le spot par rapport au strike »)

| | Call | Put |
|---|---|---|
| **ITM** (*in the money*, dans la monnaie) | $S > K$ | $S < K$ |
| **ATM** (*at the money*, à la monnaie) | $S \approx K$ | $S \approx K$ |
| **OTM** (*out of the money*, hors de la monnaie) | $S < K$ | $S > K$ |

Sur un desk, on parle plutôt en **delta** (« le put 25 delta ») ou en **% du spot/forward** (« le put 90 % ») qu'en euros, parce que c'est comparable d'un sous-jacent à l'autre.

## 3. Les quatre positions de base (schéma)

![Payoffs de base](../figures/01_payoffs_base.png)

```
     LONG CALL                 SHORT CALL               LONG PUT                  SHORT PUT
P&L                       P&L                       P&L                       P&L
 |         /               |  ______                 |\                        |        ______
 |        /                |        \                | \                       |       /
-+-------/---- S_T        -+---------\--- S_T       -+--\--------- S_T        -+------/------- S_T
 |______/                  |          \              |   \______               |     /
       K                            K                      K                         K
```

### Les payoffs (valeur à l'échéance, hors prime)

$$\text{Call long} : (S_T - K)^+ \qquad \text{Put long} : (K - S_T)^+ \qquad \text{avec } x^+ = \max(x, 0)$$

Les positions short sont exactement l'opposé (multipliées par −1). **L'option est un jeu à somme nulle** : ce que gagne l'acheteur, le vendeur le perd.

| Variable | Signification | Unité |
|---|---|---|
| $S_T$ | Prix du sous-jacent à l'échéance | devise (€) |
| $K$ | Strike | devise (€) |
| $(x)^+$ | Partie positive : $x$ si $x>0$, sinon 0 | — |

### Le P&L (profit & loss) inclut la prime

$$\text{P\&L}_{\text{long call}} = (S_T - K)^+ - C_0 \qquad \text{Point mort : } S_T^* = K + C_0$$
$$\text{P\&L}_{\text{long put}} = (K - S_T)^+ - P_0 \qquad \text{Point mort : } S_T^* = K - P_0$$

(Rigoureusement, la prime payée aujourd'hui devrait être capitalisée jusqu'à $T$ : $C_0 e^{rT}$. On le néglige souvent pour les schémas.)

## 4. Exemple numérique

Action à 100 €. Call 3 mois strike 100 à 4 €, put 3 mois strike 100 à 3,30 €. Quotité 100.

| Scénario $S_T$ | Long call | Short call | Long put | Short put |
|---|---|---|---|---|
| 80 | −4 × 100 = **−400 €** | **+400 €** | (20 − 3,30) × 100 = **+1 670 €** | **−1 670 €** |
| 100 | −400 € | +400 € | −330 € | +330 € |
| 104 | 0 € (point mort) | 0 € | −330 € | +330 € |
| 120 | (20 − 4) × 100 = **+1 600 €** | **−1 600 €** | −330 € | +330 € |

**Lecture trader** : le long call a un **effet de levier**. Pour +20 % sur l'action (+2 000 € sur 100 actions achetées 10 000 €), le call rapporte +1 600 € pour une mise de 400 € (+400 %). Mais si l'action ne monte pas, on perd **100 %** de la mise.

## 5. Les 4 façons d'être haussier / baissier

| Vue | Avec l'action | Avec des options (ce que ça change) |
|---|---|---|
| Haussier fort | Acheter l'action | **Long call** : perte limitée, levier, mais paie la valeur temps |
| Haussier modéré | — | **Short put** : encaisse la prime, « on veut bien acheter à $K$ − prime » |
| Baissier fort | Vendre à découvert | **Long put** : perte limitée, pas de *short squeeze* illimité |
| Baissier modéré | — | **Short call** : encaisse la prime, risque illimité si ça monte |

Et deux vues que **seules les options** permettent d'exprimer :

- **« Ça va beaucoup bouger, je ne sais pas dans quel sens »** → long vol (long straddle, long strangle).
- **« Ça ne va pas bouger »** → short vol (short straddle, iron condor, butterfly).

C'est le cœur du métier : **une option est un pari sur la direction ET sur l'amplitude** du mouvement. Le module 08 décline toutes les combinaisons.

## 6. Marché : où et comment se traitent les options

- **Marchés organisés (listés)** : Eurex (Euro Stoxx 50, DAX, Bund), Euronext (CAC 40, actions), CBOE (S&P 500, VIX), CME (futures de taux, matières premières). Contrats standardisés, chambre de compensation (*clearing house*) qui garantit la bonne fin, appels de marge quotidiens.
- **Gré à gré (OTC)** : contrats sur mesure entre banques et clients (options de change, exotiques, produits structurés). Documentation ISDA, risque de contrepartie (collatéral via CSA).
- **Le vendeur d'option dépose une marge** (il porte le risque) ; l'acheteur paie juste la prime.

> **Lien avec ton expérience** : sur un desk de *sales trading* de dérivés listés, la journée consiste à prendre des ordres clients (spreads, straddles, risk reversals), les faire exécuter sur Eurex/CME, et surveiller les échéances (3e vendredi du mois pour la plupart des contrats equity).

## 7. Interprétation trading : pourquoi acheter ou vendre une option ?

1. **Spéculer avec levier** (long call/put).
2. **Se couvrir** : un gérant détenant le CAC 40 achète des puts (assurance de portefeuille).
3. **Générer du revenu** : un détenteur d'actions vend des calls (covered call).
4. **Trader la volatilité** : acheter de l'option et la couvrir en delta = parier que la vol réalisée dépassera la vol implicite (module 10).
5. **Construire des produits structurés** : un capital garanti = zéro-coupon + call (module 13).

## 8. Comment on couvre (aperçu)

Le vendeur d'un call perd si le spot monte. Il achète donc une quantité $\Delta$ d'actions (le **delta**, entre 0 et 1), qu'il ajuste en permanence : c'est le **delta hedging**. Toute la suite du cours explique d'où vient le prix de l'option : **c'est le coût de cette couverture**.

## 9. En Python

```python
from optionslab.strategies import Leg
import numpy as np
ST = np.array([80, 100, 104, 120])
call = Leg("call", qty=+1, K=100)          # long call
put_short = Leg("put", qty=-1, K=100)       # short put
print(call.payoff(ST) - 4.0)                # P&L long call, prime 4
print(put_short.payoff(ST) + 3.30)          # P&L short put, prime 3.30
```

## 10. Questions d'entretien

1. **Quelle est la perte maximale du vendeur d'un put de strike 50 vendu 2 € ?** → 48 € par action (si l'action tombe à 0 : il achète à 50 une action sans valeur, moins la prime encaissée).
2. **Un call et un put ATM de même échéance valent-ils la même chose ?** → Non en général : par la parité (module 02), $C - P = S - Ke^{-rT}$. Avec des taux positifs et sans dividende, le call ATM vaut plus que le put ATM.
3. **Pourquoi la valeur temps est-elle maximale à la monnaie ?** → C'est là que l'incertitude sur l'exercice est maximale : une option très ITM se comporte comme l'action, une très OTM comme zéro ; à la monnaie, l'optionalité vaut le plus.
4. **Différence entre être long d'un put et short d'un call ?** → Les deux sont baissiers, mais le long put est long vol (perte limitée, paie le theta) alors que le short call est short vol (gain limité à la prime, risque illimité).

## Pour aller plus loin

- Hull, *Options, futures et autres actifs dérivés*, ch. 10 (fonctionnement des marchés d'options).
- Kakushadze & Serur, *151 Trading Strategies*, §2.1 (généralités, classification directionnelle / non directionnelle).
- Bouzoubaa & Osseiran, *Exotic Options and Hybrids*, ch. 3.1-3.2.
