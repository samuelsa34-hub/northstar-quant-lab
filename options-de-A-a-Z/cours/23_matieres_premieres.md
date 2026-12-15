# Module 23 — Options sur matières premières : futures, spreads, effet Samuelson, asiatiques

> **Objectif** : adapter tout ce qui précède aux commodities : pricer sur des futures, comprendre contango et backwardation, pricer des options sur spread (crack, spark), modéliser la hausse de vol en fin de vie d'un future et pricer les options asiatiques que demandent les industriels.
> **Code** : `optionslab/commodities.py` · **Labo** : spread de Kirk, vol de Samuelson, option asiatique (APO).

---

## 1. Intuition

Un baril de pétrole ne se stocke pas comme une action : le stockage coûte, et posséder le physique rend parfois service (ne pas arrêter une raffinerie). Le sous-jacent pertinent est donc le **future** d'une échéance donnée, et chaque échéance a sa propre vol.

## 2. Contango et backwardation

$$F = S\,e^{(r + u - y)T}$$

| Terme | Sens |
|---|---|
| $u$ | Coût de stockage (/an) |
| $y$ | Rendement d'opportunité (*convenience yield*) : valeur de détenir le physique |

- **Contango** ($F > S$) : marché bien approvisionné, stockage coûteux. Exemple : $S$ = 80, $r$ = 3 %, stockage 2 % → $F_{1an}$ = **84,10**.
- **Backwardation** ($F < S$) : pénurie, le physique vaut cher maintenant. Avec $y$ = 10 % → $F_{1an}$ = **74,59**.

Les options se pricent avec **Black-76** sur le future de la bonne échéance (module 05).

## 3. L'effet Samuelson : la vol monte à l'approche de l'échéance

Un future lointain réagit peu aux chocs d'offre et de demande d'aujourd'hui ; à l'approche de son échéance, il converge vers le spot et devient aussi volatil que lui. Modèle courant :
$$\sigma(t) = \sigma_\infty + (\sigma_0 - \sigma_\infty)\,e^{-\lambda(T_{fut} - t)}$$
La vol implicite d'une option est la moyenne quadratique de $\sigma(t)$ sur sa vie.

Exemple ($\sigma_\infty$ = 25 %, $\sigma_0$ = 60 %, $\lambda$ = 3, option d'un mois) :

| Échéance du future | 1,2 mois | 3 mois | 6 mois | 1 an |
|---|---|---|---|---|
| Vol implicite | 54,3 % | 43,7 % | 33,8 % | 27,0 % |

**Conséquence** : la structure par terme des vols de commodities est fortement décroissante, et un calendar spread a un risque vega très asymétrique.

## 4. Options sur spread : formule de Kirk

Les industriels gèrent des **marges** :
- **crack spread** : prix des produits raffinés − prix du brut (raffineur) ;
- **spark spread** : prix de l'électricité − coût du gaz (centrale électrique) ;
- **calendar spread** : décembre − juin (stockage).

Payoff : $\max(F_1 - F_2 - K, 0)$. Il n'existe pas de formule exacte pour $K \neq 0$ ; l'approximation de **Kirk** remplace $F_2 + K$ par un actif log-normal :
$$\sigma_{Kirk}^2 = \sigma_1^2 - 2\rho\sigma_1\sigma_2\frac{F_2}{F_2+K} + \left(\sigma_2\frac{F_2}{F_2+K}\right)^2,\qquad C = e^{-rT}\left[F_1N(d_1) - (F_2+K)N(d_2)\right]$$

Exemple (produit raffiné 95, brut 85, strike 5, 6 mois, vols 35 % et 30 %) :

| Corrélation | 0,50 | 0,85 | 0,95 |
|---|---|---|---|
| Prix du call spread | 10,95 | 7,61 | 6,15 |

**Lecture** : plus les deux jambes sont corrélées, moins le spread bouge, moins l'option vaut. Le vendeur d'une option sur spread est **short corrélation** (il perd si la corrélation baisse).

## 5. Options asiatiques (APO)

Une compagnie aérienne achète du kérosène tous les jours : ce qui compte pour elle est le **prix moyen** du mois. Elle achète des **APO** (*Average Price Options*), sur la moyenne des fixings.

Approximation de **Lévy** : on remplace la moyenne arithmétique par une log-normale de mêmes moyenne et variance, puis Black-76.

Exemple (future 80, strike 80, 1 an, vol 35 %, 12 fixings mensuels) : APO **6,67** (vol effective 21,6 %) contre **10,79** pour l'option vanille. La moyenne lisse les chocs : l'asiatique est nettement moins chère, ce qui explique son succès auprès des consommateurs.

## 6. Particularités de marché

- **Options sur futures listés** (pétrole, gaz, métaux, agricoles) : souvent américaines sur le future, mais le prix d'exercice anticipé est faible.
- **Skew** : souvent **positif** sur les commodities dont la hausse est le risque (pénurie : pétrole, gaz, blé), à l'inverse des actions.
- **Saisonnalité** : vol du gaz plus forte en hiver, des céréales avant les récoltes.
- **Sauts** : prix négatifs possibles sur certains futures en cas de saturation du stockage (le WTI en avril 2020) → Bachelier plutôt que Black.

## 7. Questions d'entretien

1. **Contango vs backwardation ?** → Futures au-dessus ou en dessous du spot ; coût de stockage vs rendement d'opportunité.
2. **Qu'est-ce que l'effet Samuelson ?** → La vol d'un future augmente à l'approche de son échéance.
3. **Comment pricer une option sur crack spread ?** → Formule de Kirk ou Monte-Carlo à deux facteurs corrélés.
4. **Pourquoi un consommateur préfère-t-il une option asiatique ?** → Elle couvre son prix moyen d'achat et coûte moins cher qu'une vanille.
5. **Le skew du pétrole est souvent positif : pourquoi ?** → Le risque principal est une flambée des prix (pénurie).

## Pour aller plus loin

- Hull, ch. 35 (dérivés sur l'énergie et les matières premières).
- Kakushadze & Serur, §9 (stratégies sur commodities : roll yield, contango/backwardation).
- Kirk, « Correlation in the energy markets » (1995) ; Lévy, « Pricing European average rate currency options » (1992).
