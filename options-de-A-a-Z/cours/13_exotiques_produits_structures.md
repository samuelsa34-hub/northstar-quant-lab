# Module 13 — Options exotiques et produits structurés

> **Objectif** : comprendre les exotiques les plus traités (digitales, barrières, asiatiques, lookbacks, quantos, multi-actifs, cliquets, autocalls), leur pricing, et surtout **leurs risques pour le desk qui les couvre**.
> **Code** : `optionslab/exotics.py` · **Figures** : `12_barrieres.png`, `13_digitale.png`
> **Source principale** : Bouzoubaa & Osseiran, *Exotic Options and Hybrids* (2010).

**Paramètres communs** : $S = K = 100$, $T = 1$, $r = 3\,\%$, vol 25 %, $q = 0$ (call vanille = **11,35**).

---

## 1. Digitales (binaires)

### Payoffs et prix
| Type | Payoff | Prix BSM |
|---|---|---|
| Cash-or-nothing call | $Q\,\mathbb{1}_{S_T > K}$ | $Q\,e^{-rT}N(d_2)$ |
| Asset-or-nothing call | $S_T\,\mathbb{1}_{S_T > K}$ | $S e^{-qT}N(d_1)$ |

**Décomposition fondamentale** : call vanille = asset-or-nothing − $K$ × cash-or-nothing.

Exemple : digitale qui paie 100 si $S_T > 100$ → **48,33** (≈ 100 × probabilité risque-neutre actualisée).

### Le smile change tout
En pratique on réplique une digitale par un **call spread serré** : $\frac{C(K-\epsilon) - C(K+\epsilon)}{2\epsilon}$. Avec un smile :
$$\text{Digitale} = e^{-rT}N(d_2) - \mathcal{V}(K)\,\frac{\partial\sigma}{\partial K}$$
Avec un skew négatif (−15 points par unité de log-strike), la digitale passe de 48,33 à **54,14** : **+12 %**. Ignorer le skew sur une digitale est une erreur classique.

### Risques
![Digitale](../figures/13_digitale.png)

À l'approche de l'échéance, le delta devient infini au strike : impossible à couvrir. Les desks **surcouvrent** en bookant un call spread (ex. 99/100) : ils paient un peu plus mais le risque est borné (*digital overhedge*).

## 2. Barrières

### Les 8 types
**Knock-out** (désactivante) : l'option meurt si la barrière $H$ est touchée. **Knock-in** (activante) : l'option naît si $H$ est touchée. Down/up selon la position de $H$ par rapport au spot.

**Parité in-out** : knock-in + knock-out = vanille (testé dans le code).

| Barrière (call K = 100) | Prix |
|---|---|
| Down-and-out, H = 80 | **10,96** (vanille 11,35 : la barrière enlève peu) |
| Down-and-in, H = 80 | 0,39 |
| Up-and-out, H = 130 | **2,18** (l'upside au-delà de 130 est supprimé : c'est là qu'était la valeur) |
| Up-and-in, H = 130 | 9,17 |

**Pourquoi acheter une barrière ?** Moins chère que la vanille, adaptée à une vue précise (« ça monte mais pas au-delà de 130 »).

Formules : Reiner-Rubinstein (1991), implémentées dans `barrier_price` (8 cas, sans rebate).

### Barrière discrète
Les contrats observent souvent la barrière à la clôture quotidienne. Correction de **Broadie-Glasserman-Kou** : une barrière discrète ≈ une barrière continue décalée de $H e^{\pm 0{,}5826\,\sigma\sqrt{dt}}$ (vers l'extérieur).

### Risques (Bouzoubaa ch. 10)
![Barrières](../figures/12_barrieres.png)

- **Up-and-out call** : près de la barrière, le prix chute vers 0 → **delta négatif** et **gamma très négatif**. Un vendeur doit vendre massivement quand le spot approche de $H$.
- **Down-and-in put** (dans les autocalls) : delta > 1 en valeur absolue juste au-dessus de la barrière, saut de delta à l'activation (voir étude de cas 11, module 11).
- **Vega ambigu** : une barrière knock-out peut avoir un vega **négatif** (plus de vol = plus de chances d'être désactivé).
- Couverture pratique : **barrier shift** (décaler la barrière de couverture de 1-3 %), réplication statique par des vanilles (Carr-Bowie).

## 3. Asiatiques

Payoff sur la **moyenne** : $(\bar S - K)^+$. La moyenne est moins volatile que le spot final → **moins chère** qu'une vanille (vol effective ≈ $\sigma/\sqrt{3}$ en moyenne continue).
- Géométrique : formule fermée (Kemna-Vorst) — 5,94 sur notre exemple 12 fixings (vol 20 %, r 5 %).
- Arithmétique : Monte-Carlo + contrôle → **6,16**.
**Usages** : matières premières (un consommateur achète chaque jour), change, produits structurés (moyenne des derniers fixings pour éviter la manipulation de clôture). **Risque** : le delta s'éteint progressivement à mesure que les fixings sont connus.

## 4. Lookbacks

« Acheter au plus bas, vendre au plus haut » : $S_T - \min S_t$ (call à strike flottant). Toujours exercé → cher : **19,69** contre 11,35 pour la vanille. Formule de Goldman-Sosin-Gatto ; correction de discrétisation significative (le min discret est au-dessus du min continu). Rarement vendu seul ; présent dans des produits structurés « meilleur point d'entrée ».

## 5. Options sur plusieurs actifs (corrélation)

### Option d'échange (Margrabe)
$\max(S_2 - S_1, 0)$ : la vol pertinente est celle du **ratio** : $\sigma^2 = \sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2$. Exemple (vols 25 %/30 %, ρ = 0,5) : **11,07**. Base des **options d'outperformance**.

### Basket, worst-of, best-of (Bouzoubaa ch. 7-9)

3 actifs, vol 25 %, 1 an, ATM, en % du nominal :

| Corrélation | Call basket (équipondéré) | Put worst-of |
|---|---|---|
| 0,2 | 8,31 % | **17,12 %** |
| 0,5 | 9,57 % | 15,07 % |
| 0,8 | 10,67 % | 12,44 % |

**Lecture** :
- Le **basket** a une vol plus faible que ses composants (diversification) : son prix **monte avec la corrélation**. Acheteur de basket = **long corrélation**.
- Le **worst-of** : plus la corrélation est faible, plus le pire des trois est mauvais → le put worst-of **baisse avec la corrélation**. Le vendeur de put worst-of (l'investisseur d'un autocall worst-of) est **long corrélation** ; la banque qui l'achète est **short corrélation**. Les banques ont donc structurellement une position de corrélation à gérer.
- **Best-of** : l'inverse du worst-of.

### Quanto
Payoff d'une action étrangère payé dans ta devise à un **change fixé**. Ajustement de drift : $q_{eff} = q + \rho_{S,FX}\,\sigma_S\,\sigma_{FX}$.
Exemple (vol FX 10 %, $r_{dom}$ 3 %, $r_{for}$ 4 %) : ρ = −0,3 → **12,43** ; ρ = +0,3 → **11,50**. Le vendeur porte un risque de **corrélation action/change** non couvrable directement.

### Rainbow, mountain range (Bouzoubaa ch. 9, 15)
- **Himalaya** : à chaque date, on retient la meilleure performance parmi les actifs restants puis on la retire du panier. Exemple 3 actifs, ρ = 0,5, 3 ans : **12,52 %**.
- **Everest, Altiplano, Atlas, Kilimanjaro** : variantes (pire performance sur 10-25 ans, coupons conditionnels, retrait des extrêmes…). Pricing exclusivement Monte-Carlo, très sensibles à la corrélation.

## 6. Options à départ différé et cliquets (Bouzoubaa ch. 13-14)

- **Forward start** : option dont le strike est fixé plus tard ($K = S_{t_1}$). Prix ∝ $S_0$ ; c'est un pari sur la **vol forward**.
- **Cliquet (ratchet)** : somme de rendements périodiques, chacun cappé et flooré localement, avec un floor global.
  Exemple : 3 ans, mensuel, cap local +5 %, floor local −3 %, floor global 0 → **9,96 %** du nominal.
  **Risque** : vol forward et **skew forward** — un modèle à vol locale et un modèle à vol stochastique donnent des prix très différents. C'est l'exemple classique du **risque de modèle**.
- **Reverse cliquet** : coupon élevé dont on soustrait les pires rendements : l'investisseur vend des puts forward.
- **Napoléon** : coupon annuel = max(0, C + pire rendement mensuel de l'année). Exemple 3 ans, C = 8 % : **93,61** pour 100 de nominal (l'investisseur vend des puts forward-start).

## 7. Les produits structurés

### Architecture
Un produit structuré = **obligation zéro-coupon** (protection du capital ou financement) + **dérivés** (le « moteur » de performance). La banque émettrice prend une **marge** et couvre les dérivés sur son desk d'exotiques.

```
     100 € investis
     ├── ~86 € : zéro-coupon 5 ans (rendra 100 à l'échéance)
     ├── ~12 € : options (call, digitales, barrières...)
     └── ~2 €  : marge de structuration et distribution
```

### Exemple 1 : Capital garanti avec participation
Zéro-coupon + call ATM. Participation = budget d'options / prix du call. Plus les taux sont hauts (zéro-coupon moins cher), plus la participation est forte.

### Exemple 2 : Reverse convertible
Coupon élevé ; à l'échéance, remboursement en actions si l'action a baissé sous le strike. L'investisseur est **short put** (souvent down-and-in).

### Exemple 3 : Autocall (Athéna / Phoenix) — Bouzoubaa ch. 12

Mécanique (annuelle, 5 ans) :
1. Si l'action ≥ 100 % de son niveau initial à une date d'observation : **remboursement anticipé** à 100 % + coupons.
2. **Phoenix** : coupon payé si l'action ≥ barrière de coupon (ex. 70 %), avec effet **mémoire**.
3. À l'échéance, si jamais rappelé : capital rendu si l'action ≥ 60 % ; sinon perte en capital égale à la baisse (**put down-and-in** vendu par l'investisseur).

Simulation (vol 25 %, $r$ 3 %, $q$ 2 %) :

| Produit | Valeur théorique (pour 100) | Proba de rappel en an 1 | Durée de vie moyenne | Proba de perte en capital |
|---|---|---|---|---|
| Athéna 8 %/an | **93,05** | 46,6 % | 2,6 ans | 16,6 % |
| Phoenix 7 %, barrière coupon 70 % | **97,24** | 46,6 % | 2,6 ans | 16,6 % |

L'écart à 100 = marge de l'émetteur + coût de financement + frais de distribution. Le client **vend de la vol** (put DI), **vend du dividende** (le forward plus bas favorise la baisse) et, dans un worst-of, **vend de la corrélation basse**.

**Risques du desk** (gigantesques en agrégé) : long vega à la baisse, short dividende, short corrélation, gamma de barrière. En 2020, la chute des dividendes et la baisse brutale des indices ont provoqué de lourdes pertes sur ces books.

## 8. Comment un desk couvre ses exotiques

| Risque | Mesure | Couverture |
|---|---|---|
| Delta, gamma | Bump & reprice | Sous-jacent, vanilles |
| Vega par strike/maturité | Vega « bucketé » sur la surface | Vanilles, var swaps |
| Skew / smile | Vanna, volga, sensibilité aux paramètres SVI | Risk reversals, butterflies |
| Corrélation | Choc de la matrice de corrélation | Dispersion, options sur indice vs composants |
| Dividendes | Choc du dividende implicite | Futures sur dividendes |
| Modèle | Comparer vol locale / vol stochastique / sauts | Réserves de modèle (*model reserves*) |

## 9. En Python

```python
from optionslab import exotics as X
print(X.barrier_price(100, 100, 80, 1, 0.03, 0.25, 0, "call", "down-and-out"))
print(X.mc_autocall(T=5, sigma=0.25, coupon=0.08, pdi_barrier=0.6))
import numpy as np
corr = np.full((3, 3), 0.5); np.fill_diagonal(corr, 1)
print(X.mc_worst_of_put([100]*3, 1.0, 1, 0.03, [0.25]*3, corr))
```

## 10. Questions d'entretien

1. **Comment couvrir une digitale ?** → Call spread serré, en surcouvrant (strike décalé) pour borner le risque.
2. **Que vaut knock-in + knock-out ?** → La vanille.
3. **Un up-and-out call peut-il avoir un delta négatif ?** → Oui, près de la barrière.
4. **Le prix d'un put worst-of augmente ou baisse avec la corrélation ?** → Il baisse.
5. **Quels risques porte un investisseur d'autocall ?** → Short put down-and-in (krach), short vol, short dividendes, risque de crédit de l'émetteur, durée incertaine.
6. **Pourquoi un cliquet est-il sensible au modèle ?** → Il dépend de la vol et du skew **forward**, que la surface d'aujourd'hui ne fixe pas.
7. **Qu'est-ce qu'un quanto et quel est son risque spécifique ?** → Option sur actif étranger payée en devise domestique à change fixe ; risque de corrélation action/change.

## Pour aller plus loin

- Bouzoubaa & Osseiran : ch. 2 (le monde des produits structurés), 7 (corrélation, quantos), 8-9 (dispersion, worst-of, rainbow), 10 (barrières), 11 (digitales), 12 (autocalls), 13-14 (cliquets, Napoléon, lookbacks), 15 (mountain range).
- Hull, ch. 26 (options exotiques).
- Kakushadze & Serur, §12 (produits structurés et convertibles).
