# Module 20 — Options de taux : caps, floors, swaptions, Bachelier, options sur futures

> **Objectif** : pricer et lire les options de taux comme un trader taux : bon sous-jacent (forward), bon numéraire (actualisation ou annuité), bon modèle (normal ou log-normal), et options listées sur futures (Euribor, SOFR, Bund).
> **Code** : `optionslab/rates.py` · **Labo** : pricer caplet / swaption / option sur future, Black contre Bachelier.

---

## 1. Intuition

Une option de taux est un pari sur le **niveau futur d'un taux** : un emprunteur à taux variable achète un **cap** pour plafonner son coût ; un investisseur achète un **floor** pour garantir un rendement minimum ; un émetteur achète une **swaption payeuse** pour pouvoir fixer son taux plus tard.

## 2. Le bon modèle : normal (Bachelier) plutôt que log-normal

Entre 2015 et 2022, les taux euro étaient **négatifs** : le modèle de Black (log-normal) est impossible avec un forward ou un strike ≤ 0. Le marché cote donc la vol **normale**, en points de base par an.

$$\boxed{C = DF\left[(F-K)N(d) + \sigma_N\sqrt{T}\,n(d)\right],\qquad d = \frac{F-K}{\sigma_N\sqrt T}}$$

| Symbole | Sens | Unité |
|---|---|---|
| $F$ | Taux forward | décimal (0,025 = 2,5 %) |
| $K$ | Strike en taux | décimal |
| $\sigma_N$ | Vol normale | décimal/an (0,008 = 80 bp) |
| $T$ | Date de fixing / d'exercice | années |
| $DF$ | Facteur d'actualisation (ou annuité) | — |

- ATM : $C = DF\,\sigma_N\sqrt{T/2\pi} \approx 0{,}4\,\sigma_N\sqrt T$ (pas de $S$ devant : la vol est déjà en unités de taux).
- Parité normale : $C - P = DF\,(F - K)$.
- Conversion ATM : $\sigma_N \approx \sigma_{Black} \times F$. Exemple : vol Black 30 % sur un forward de 3 % → **89,7 bp** de vol normale (calcul exact).

## 3. Caplets, caps, floors

Un **caplet** paie $N\,\tau\,\max(L - K, 0)$ à la fin de la période, où $L$ est le taux fixé au début. Un **cap** est une somme de caplets.

$$\text{Caplet} = N\,\tau\,DF(T+\tau)\times\text{Bachelier}(F, K, T, \sigma_N)$$

**Exemple** : caplet 3 mois fixé dans 3 mois, forward 2,5 %, strike 2,5 %, vol 80 bp, DF 0,99, nominal 10 M€ → **3 949,53 €**. En Black avec 32 % de vol (≈ 80 bp / 2,5 %) : 3 945,32 €, quasiment pareil à la monnaie.

**Parité** : cap − floor = swap payeur (même strike, mêmes dates) — vérifiée dans les tests.

## 4. Swaptions

Une swaption payeuse donne le droit d'entrer en $T$ dans un swap où l'on **paie** le taux fixe $K$. Le sous-jacent est le **taux de swap forward** $F_S$, et le numéraire est l'**annuité** $A = \sum \tau_i DF_i$ :

$$\text{Swaption payeuse} = N \times A \times \text{Bachelier}(F_S, K, T, \sigma_N)$$

**Exemple** : swaption 1 an sur swap 5 ans (« 1y5y »), ATM à 3 %, annuité 4,6, vol 90 bp, 10 M€ → **165 162 €**. Approximation de tête : $0{,}4 \times 0{,}009 \times \sqrt1 \times 4{,}6 \times 10\text{ M}$ = 165 600 €.

**Lecture trader** : une swaption payeuse = protection contre la **hausse** des taux ; une receveuse = pari sur la baisse. La surface de vol des swaptions (expiry × ténor × strike) est le « cube de vol », calibré en SABR par case (module 15).

## 5. Options sur futures de taux courts (Euribor 3M, SOFR 3M)

Le future cote **100 − taux**. Donc :
- **call sur le future = floor sur le taux** (il gagne si les taux baissent) ;
- **put sur le future = cap sur le taux**.

**Exemple** : future Euribor à 97,50 (taux implicite 2,50 %), call strike 97,75 (taux 2,25 %), 6 mois, vol normale 90 bp → **0,148 point**. Avec un tick de 0,005 valant 12,50 € : 29,6 ticks ≈ **370 € par contrat**.

## 6. Options sur futures obligataires (Bund, Bobl, Schatz)

Sur Eurex, les options sur futures Euro-Bund sont **américaines**, l'exercice crée une position en future, et la prime est réglée selon la méthode **« futures-style »** : on ne paie pas la prime d'avance, l'option est marquée au marché chaque jour comme un future.

Conséquences :
1. **Pas d'actualisation** : prix = Black-76 sans le facteur $e^{-rT}$.
2. **L'exercice anticipé ne sert à rien** : comme on n'a pas immobilisé de prime, on ne gagne aucun intérêt à exercer tôt → américaine = européenne non actualisée.

Exemple : call Bund strike 131, future 130, 3 mois, vol 7 % → **1,3656** (futures-style) contre 1,3571 avec actualisation.

## 7. Couverture et grecques en taux

| Grecque | Unité taux | Couverture |
|---|---|---|
| Delta | Sensibilité à 1 bp du forward (DV01 de l'option) | Swaps, futures |
| Gamma | Variation du DV01 | Autres options |
| Vega | Par bp de vol normale | Swaptions / caps de même expiry et ténor |
| Bucketing | Par point de la courbe | Les flux d'un cap dépendent de plusieurs forwards |

## 8. Questions d'entretien

1. **Pourquoi le modèle normal pour les taux ?** → Taux négatifs possibles, la vol en bp est plus stable que la vol relative quand les taux sont bas.
2. **Un call sur future Euribor protège contre quoi ?** → La baisse des taux (c'est un floor).
3. **Cap − floor = ?** → Swap payeur.
4. **Quel est le numéraire d'une swaption ?** → L'annuité du swap sous-jacent.
5. **Pourquoi une option futures-style américaine n'est-elle jamais exercée tôt ?** → Pas de prime payée d'avance, donc aucun intérêt à toucher la valeur intrinsèque plus tôt.
6. **Convertis 25 % de vol Black en vol normale avec un forward à 4 %.** → ≈ 100 bp.

## Sources

- Eurex, [fiche Options on Euro-Bund Futures](https://www.eurex.com/ex-en/markets/int/long-term-interest-rates/fix-opt/government-bonds/Options-on-Euro-Bund-Futures-137308) et [factsheet fixed income options](https://www.eurex.com/resource/blob/5161680/e1760777efba8f8483048fc723e156ec/data/factsheet-fixed-income-options.pdf).
- Hull, ch. 29 (options sur obligations et taux : caps, floors, swaptions, modèle de Black).
