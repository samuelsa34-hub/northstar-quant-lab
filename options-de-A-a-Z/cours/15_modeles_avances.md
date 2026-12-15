# Module 15 — Au-delà de Black-Scholes : vol locale, vol stochastique, sauts, SABR

> **Objectif** : comprendre pourquoi on a besoin d'autres modèles, ce que chacun explique du smile, et quand l'utiliser.
> **Code** : `optionslab/models.py`

---

## 1. Le problème

Black-Scholes avec une seule vol ne reproduit pas le smile. On peut soit **interpoler** la surface (SVI, module 07) pour les vanilles, soit utiliser un **modèle dynamique** cohérent avec la surface pour pricer et couvrir les **exotiques**. Le choix du modèle change le prix des exotiques (barrières, cliquets) même si tous reproduisent les mêmes vanilles : c'est le **risque de modèle**.

## 2. Vol locale (Dupire, 1994)

$$\frac{dS}{S} = (r-q)dt + \sigma_{loc}(S, t)\,dW$$

Il existe une **unique** fonction $\sigma_{loc}(K, T)$ qui reprice toutes les vanilles :
$$\boxed{\sigma_{loc}^2(K,T) = \frac{\dfrac{\partial C}{\partial T} + (r-q)K\dfrac{\partial C}{\partial K} + qC}{\dfrac{1}{2}K^2\dfrac{\partial^2 C}{\partial K^2}}}$$

- Numérateur : coût du temps (calendar spread) ; dénominateur : densité (butterfly). Si l'un des deux est négatif → arbitrage.
- Règle de pouce : la vol locale varie environ **deux fois plus vite** en strike que la vol implicite (la vol implicite est une moyenne des vols locales le long du chemin).
- **Défaut** : la dynamique du smile est irréaliste — quand le spot baisse, le smile se déplace vers la gauche, alors qu'en pratique il « suit » le spot ; le **skew forward s'aplatit** → sous-estime les cliquets et produits à départ différé.

## 3. Volatilité stochastique (Heston, 1993)

$$\frac{dS}{S} = (r-q)dt + \sqrt{v}\,dW_1, \qquad dv = \kappa(\theta - v)dt + \xi\sqrt{v}\,dW_2, \qquad d\langle W_1, W_2\rangle = \rho\,dt$$

| Paramètre | Rôle | Effet sur le smile |
|---|---|---|
| $v_0$ | Variance initiale | Niveau court terme |
| $\theta$ | Variance de long terme | Niveau long terme |
| $\kappa$ | Vitesse de retour à la moyenne | Forme de la structure par terme |
| $\xi$ | Vol de la variance (vol of vol) | **Courbure** (smile, ailes) |
| $\rho$ | Corrélation spot/vol | **Pente** (skew) : $\rho < 0$ en equity |

Condition de Feller : $2\kappa\theta > \xi^2$ (la variance ne touche pas 0).

Exemple ($v_0 = \theta = 0{,}04$, $\kappa = 2$, $\xi = 0{,}5$, $\rho = -0{,}7$, 1 an) → vols implicites :

| K | 80 | 90 | 100 | 110 | 120 |
|---|---|---|---|---|---|
| IV Heston | 23,65 % | 21,15 % | 18,75 % | 16,58 % | 14,95 % |

Le skew vient de $\rho = -0{,}7$ : quand le spot baisse, la variance monte → la queue gauche s'épaissit. Pricing semi-analytique par transformée de Fourier (`heston_price`).

**Défaut** : le skew court terme est trop faible (une diffusion ne peut pas produire assez vite un gros mouvement) → on ajoute des sauts (Bates) ou on passe à la **vol stochastique locale (SLV)**, le standard actuel des desks exotiques.

## 4. Sauts (Merton, 1976)

Diffusion + sauts de Poisson d'intensité $\lambda$, de taille log-normale ($\mu_J$, $\sigma_J$). Le prix est une somme pondérée de prix BS (`merton_jump_price`).

Exemple 3 mois, vol diffusive 15 %, 1 saut/an en moyenne de −10 % ± 10 % :

| K | 80 | 100 | 120 |
|---|---|---|---|
| IV Merton | 26,44 % | 19,19 % | 17,31 % |

Les sauts produisent un **skew court terme très prononcé** qui s'aplatit avec la maturité (la diffusion domine à long terme) — exactement ce qu'on observe sur les indices.

## 5. SABR (Hagan et al., 2002) — le standard des taux

$$dF = \alpha F^\beta dW_1, \qquad d\alpha = \nu\,\alpha\,dW_2, \qquad d\langle W_1, W_2\rangle = \rho\,dt$$

| Paramètre | Rôle |
|---|---|
| $\alpha$ | Niveau de vol |
| $\beta$ | Élasticité : 0 = normal (Bachelier), 1 = log-normal ; fixé souvent à 0,5 |
| $\rho$ | Pente du smile |
| $\nu$ | Vol de vol : courbure |

La formule de Hagan donne directement la vol implicite (`sabr_implied_vol`). Usage : swaptions, caps/floors, une calibration par maturité/ténor. Défaut : densité négative pour des strikes très bas (corrigé par SABR « arbitrage-free »).

## 6. Bachelier (modèle normal)

$dF = \sigma_N\,dW$ : le sous-jacent suit une loi **normale** (peut devenir négatif). Redevenu standard pour les taux depuis les taux négatifs (2015-2021) et pour les spreads. La vol est cotée en **points de base** par an (« vol normale 80 bp »). Approximation : $\sigma_N \approx \sigma_{LN} \times F$.

## 7. Quel modèle pour quoi ?

| Produit | Modèle typique | Pourquoi |
|---|---|---|
| Vanilles listées | BS + surface SVI | Convention de marché |
| Barrières, américaines | Vol locale ou SLV | Reprice les vanilles, dépend du chemin |
| Cliquets, forward-start | Vol stochastique / SLV | Skew forward réaliste |
| Courtes maturités, krachs | Sauts (Bates, Merton) | Skew court terme |
| Taux (swaptions) | SABR, Bachelier | Convention, taux négatifs |
| Multi-actifs | Vol locale multi-actifs + corrélation | Complexité contrôlée |

## 8. Questions d'entretien

1. **Qu'est-ce que la vol locale ?** → La fonction $\sigma(S,t)$ unique qui reprice toutes les vanilles (Dupire).
2. **Comment Heston génère-t-il un skew ?** → Corrélation négative spot/variance.
3. **Pourquoi ajouter des sauts ?** → Une diffusion ne peut pas expliquer le skew très pentu des options courtes.
4. **Que signifie β dans SABR ?** → L'élasticité de la vol au niveau du forward (normal ↔ log-normal).
5. **Pourquoi deux modèles calibrés sur les mêmes vanilles donnent-ils des prix différents pour un cliquet ?** → Ils impliquent des dynamiques différentes du smile futur (skew forward).

## Pour aller plus loin

- Hull, ch. 27 (modèles avancés), ch. 29-33 (modèles de taux).
- Bouzoubaa & Osseiran, ch. 4.3 (modèles de volatilité), ch. 9.4.
