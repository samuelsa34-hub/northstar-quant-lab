# Module 14 — La volatilité comme classe d'actifs : variance swaps, VIX, dispersion

> **Objectif** : trader la vol « pure », sans risque de delta ni de chemin, comprendre le VIX, et savoir ce qu'est un trade de dispersion (corrélation).
> **Code** : `optionslab/vol_derivatives.py`
> **Sources** : Bouzoubaa & Osseiran ch. 16 ; Kakushadze & Serur §7 ; Demeterfi, Derman, Kamal & Zou (1999).

---

## 1. Pourquoi des dérivés de volatilité ?

Un straddle delta-hedgé est un pari sur la vol, mais imparfait :
- son exposition à la vol **dépend du spot** (le gamma se concentre près du strike) ;
- il faut le re-couvrir (coûts, erreur discrète) ;
- son P&L dépend du **chemin**.

Le **variance swap** résout ces trois problèmes : il paie directement la variance réalisée.

## 2. Le variance swap

### Payoff
$$\text{Payoff} = N_{var}\left(\sigma_{\text{réalisée}}^2 - K_{var}\right), \qquad \sigma_{\text{réalisée}}^2 = \frac{252}{n}\sum_{i=1}^{n}\ln^2\frac{S_i}{S_{i-1}}$$

| Terme | Sens | Unité |
|---|---|---|
| $N_{var}$ | Nominal de variance | € par point de variance |
| $K_{var}$ | Strike (coté en vol, ex. 22) | vol² |
| $N_{vega} = 2K\,N_{var}$ | Nominal vega : P&L ≈ $N_{vega}(\sigma_r - K)$ pour de petits écarts | € par point de vol |

**Exemple** : vega notional 100 000 €, strike 20. Vol réalisée 25 → $N_{var} = 100\,000/(2 \times 20) = 2\,500$ €/pt de variance ; payoff = 2 500 × (625 − 400) = **562 500 €**. (Approximation linéaire : 100 000 × 5 = 500 000 € : la variance est **convexe** en vol, l'acheteur gagne plus à la hausse qu'il ne perd à la baisse.)

### Pourquoi est-il réplicable ? (l'idée géniale)

1. Un portefeuille d'options pondérées en $1/K^2$ a un **gamma cash** ($\frac{1}{2}\Gamma S^2$) **constant**, quel que soit le spot. Donc son P&L de delta-hedge vaut exactement $\propto \sigma_r^2 - \sigma_i^2$ sans dépendance au chemin.
2. Ce portefeuille réplique un **contrat log** ($-\frac{2}{T}\ln(S_T/F)$).

$$\boxed{K_{var} = \frac{2e^{rT}}{T}\left[\int_0^F \frac{P(K)}{K^2}dK + \int_F^\infty \frac{C(K)}{K^2}dK\right]}$$

**Conséquences** :
- Avec un smile plat à 25 %, $K_{var}$ = **25,00 %** (vérifié par `variance_swap_strike`).
- Avec le skew equity (vol ATM 25 %), $K_{var}$ = **26,07 %** : les puts OTM, pondérés en $1/K^2$, ont plus de poids → **le strike de var swap est au-dessus de la vol ATM**. L'écart est une mesure du skew.

### Mark-to-market en cours de vie
La variance est **additive dans le temps** :
$$\mathbb{E}[\sigma^2_{totale}] = \frac{t}{T}\sigma^2_{\text{réalisée}\,[0,t]} + \frac{T-t}{T}\sigma^2_{implicite\,[t,T]}$$

## 3. Le volatility swap

Payoff $N(\sigma_r - K_{vol})$. Non répliquable statiquement (la racine carrée n'est pas linéaire en variance). Par Jensen, $\mathbb{E}[\sigma] \le \sqrt{\mathbb{E}[\sigma^2]}$ ⇒ **$K_{vol} < K_{var}$**. Ajustement de convexité :
$$K_{vol} \approx \sqrt{K_{var}} - \frac{\text{Var}(\sigma^2)}{8\,K_{var}^{3/2}}$$
Exemple : $K_{var}$ = 26 %, variance de la variance 0,002 → $K_{vol}$ ≈ **24,58 %**. L'écart est le prix de la **vol de vol**.

## 4. Le VIX

Le VIX (CBOE) est la racine du strike de variance swap 30 jours sur le S&P 500, calculé avec la formule discrète :
$$\sigma^2 = \frac{2}{T}\sum_i \frac{\Delta K_i}{K_i^2}e^{rT}Q(K_i) - \frac{1}{T}\left(\frac{F}{K_0} - 1\right)^2$$
(`vix_style_index`). Équivalents : VSTOXX (Euro Stoxx 50), VDAX.

**Ce que le VIX n'est pas** : ce n'est pas un actif investissable. Les **futures VIX** convergent vers le VIX à l'échéance ; la courbe est souvent en **contango** (futures > spot), d'où l'érosion des ETP long VIX (*roll down*). Les options sur VIX dépendent de la **vol de la vol** (le smile du VIX est **positif** : les calls VIX sont chers, ils servent de couverture de krach).

## 5. Corrélation et dispersion

### Relation fondamentale
Variance d'un indice de $n$ actions de poids $w_i$ :
$$\sigma_I^2 = \sum_i w_i^2\sigma_i^2 + \sum_{i\neq j}w_iw_j\rho_{ij}\sigma_i\sigma_j$$
Avec une corrélation moyenne $\bar\rho$ : la **corrélation implicite** est le $\bar\rho$ qui égalise la vol implicite de l'indice et celle des composants :
$$\bar\rho_{impl} \approx \frac{\sigma_I^2 - \sum w_i^2\sigma_i^2}{\left(\sum w_i\sigma_i\right)^2 - \sum w_i^2\sigma_i^2}$$

### Le trade de dispersion
- **Vendre** de la vol (variance swaps ou straddles) sur l'**indice** ;
- **Acheter** de la vol sur les **composants** ;
- Nominaux ajustés (vega-neutre ou theta-neutre).

On est **short corrélation** : on gagne si les actions bougent individuellement (stock picking, saison de résultats) sans que l'indice bouge. On perd en **krach**, quand toutes les corrélations montent vers 1. La corrélation implicite est en moyenne **au-dessus** de la corrélation réalisée : prime de risque de corrélation, que les hedge funds récoltent et que les banques (structurellement short corrélation via les autocalls worst-of) achètent pour se couvrir.

## 6. Autres instruments

| Instrument | Payoff | Usage |
|---|---|---|
| Gamma swap | Variance pondérée par $S_i/S_0$ | Moins de risque de queue que le var swap (pas d'explosion en krach) |
| Corridor variance swap | Variance comptée seulement si $S$ est dans un corridor | Vendre la variance « haute » ou « basse » |
| Conditional variance | Variance comptée seulement si $S$ < niveau | Couvrir le skew |
| Options sur variance réalisée | $(\sigma_r^2 - K)^+$ | Vol de vol |
| Correlation swap | $\bar\rho_{\text{réalisée}} - K$ | Trader la corrélation directement |

## 7. Questions d'entretien

1. **Pourquoi un var swap est-il plus « propre » qu'un straddle delta-hedgé ?** → Exposition à la variance indépendante du spot et du chemin, réplication statique + delta-hedge d'un contrat log.
2. **Pourquoi $K_{var}$ > vol ATM en equity ?** → Pondération $1/K^2$ des puts OTM chers (skew).
3. **Strike de vol swap vs var swap ?** → Vol swap plus bas (convexité, Jensen).
4. **Qu'est-ce que la dispersion et quel est son risque ?** → Short vol indice / long vol composants = short corrélation ; risque : krach (corrélation → 1).
5. **Pourquoi les ETF long VIX perdent-ils de la valeur dans le temps ?** → Contango des futures VIX : on achète cher le future suivant et il converge vers un spot plus bas.

## Pour aller plus loin

- Bouzoubaa & Osseiran, ch. 16 (dérivés de volatilité : var swaps, variantes, options sur variance, VIX, dispersion de variance) ; ch. 7-8 (corrélation, dispersion).
- Kakushadze & Serur, §7 (stratégies sur la volatilité : VIX futures basis, volatility carry, skew, dispersion).
- Hull, ch. 26 (options sur volatilité).
