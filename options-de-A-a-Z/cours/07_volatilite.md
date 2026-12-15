# Module 07 — La volatilité : historique, implicite, smile, surface

> **Objectif** : distinguer les trois volatilités, savoir les calculer, comprendre **pourquoi** le smile existe et comment une surface de vol se construit et se contrôle (absence d'arbitrage).
> **Code** : `optionslab/volatility.py`, `optionslab/implied_vol.py` · **Figure** : `figures/06_smile_skew.png`

---

## 1. Les trois volatilités (à ne jamais confondre)

| | Vol réalisée (historique) | Vol implicite | Vol future réalisée |
|---|---|---|---|
| Question | Combien ça **a** bougé ? | Combien le marché **price** que ça va bouger ? | Combien ça **va** bouger ? |
| Source | Série de prix passés | Prix d'options (inversion de BS) | Inconnue aujourd'hui |
| Usage | Référence, calibration | Cotation, mark-to-market | Décide du P&L d'un delta-hedger |

**Le métier de trader de vol : acheter la vol implicite quand on pense que la vol future réalisée sera plus haute, la vendre dans le cas contraire.** En moyenne, la vol implicite est un peu au-dessus de la vol réalisée : c'est la **prime de risque de volatilité** (les acheteurs paient pour l'assurance).

## 2. Mesurer la vol réalisée

### Close-to-close (référence)

$$\sigma = \sqrt{252}\times\text{écart-type}\left(\ln\frac{C_t}{C_{t-1}}\right)$$

| Symbole | Sens | Unité |
|---|---|---|
| $C_t$ | Cours de clôture du jour $t$ | € |
| 252 | Jours de bourse par an | jours |
| $\sigma$ | Vol annualisée | /√an |

**Pourquoi $\sqrt{252}$ ?** Les variances de rendements indépendants s'additionnent : $\text{Var}_{an} = 252 \times \text{Var}_{jour}$ ⇒ $\sigma_{an} = \sqrt{252}\,\sigma_{jour}$. **Règle des 16** : $\sqrt{256} = 16$ ⇒ vol 16 % ≈ 1 % par jour ; vol 32 % ≈ 2 % par jour.

### Estimateurs « range » (plus efficaces)

| Estimateur | Données | Idée | Efficacité vs close-close |
|---|---|---|---|
| Parkinson | High, Low | Le range intraday contient plus d'info que la clôture | ≈ 5× |
| Garman-Klass | OHLC | Ajoute open-close | ≈ 7× |
| Rogers-Satchell | OHLC | Robuste au drift | |
| **Yang-Zhang** | OHLC + gaps | Gère les sauts d'ouverture (overnight) | Le plus robuste |

Tous dans `optionslab/volatility.py`.

### Prévoir : EWMA et GARCH

- **EWMA** (RiskMetrics) : $\sigma_t^2 = \lambda\sigma_{t-1}^2 + (1-\lambda)r_{t-1}^2$, $\lambda = 0{,}94$. Réagit vite, mais pas de retour à la moyenne.
- **GARCH(1,1)** : $\sigma_t^2 = \omega + \alpha r_{t-1}^2 + \beta\sigma_{t-1}^2$. Retour à la moyenne vers $V_L = \omega/(1 - \alpha - \beta)$ avec une demi-vie $\ln 0{,}5/\ln(\alpha+\beta)$. Explique la forme de la **structure par terme** : après un choc, la vol courte est au-dessus de la vol longue (*backwardation* de vol) puis converge.

## 3. La vol implicite

C'est l'unique $\sigma$ tel que $\text{BS}(\sigma) = $ prix de marché. Unique car $\mathcal{V} > 0$ (prix strictement croissant en $\sigma$).

**Algorithme** (`implied_vol`) : Newton-Raphson $\sigma_{n+1} = \sigma_n - \frac{\text{BS}(\sigma_n) - P}{\mathcal{V}(\sigma_n)}$, départ Brenner-Subrahmanyam $\sigma_0 = P/(0{,}4\,S\sqrt{T})$, repli sur Brent (bissection) si vega ≈ 0.

**Exemple** : call 100/100/1 an, $r = 3\,\%$, prix de marché 10,00 € → vol implicite **21,52 %** (à 20 % le prix était 9,41 ; il faut +1,5 point pour +0,59 €, cohérent avec un vega de 0,39).

**Pourquoi coter en vol et pas en prix ?** La vol est comparable entre strikes, maturités et sous-jacents ; elle est stable quand le spot bouge (le prix ne l'est pas) ; elle se compare directement à la vol réalisée.

## 4. Le smile et le skew

Si BS était vrai, toutes les options d'un même sous-jacent auraient la même vol implicite. En pratique :

![Smile](../figures/06_smile_skew.png)

| Marché | Forme typique | Explication économique |
|---|---|---|
| **Actions / indices** | **Skew** descendant : puts OTM chers | Demande d'assurance (puts), krachs (sauts à la baisse), effet de levier (action ↓ → dette/fonds propres ↑ → vol ↑), corrélation spot/vol négative |
| **Change (FX)** | **Smile** plus symétrique | Les deux devises peuvent s'apprécier ; skew selon la devise refuge |
| **Matières premières** | Skew souvent **positif** (calls chers) | Risque de pénurie / pic de prix (pétrole, gaz, agricole) |
| **Taux** | Dépend du niveau (normal vs log-normal) | Modèles SABR / Bachelier |

**Lecture mathématique** : la vol implicite par strike encode la **distribution risque-neutre**. Un skew négatif = une queue gauche plus épaisse que la log-normale (krachs) et une queue droite plus fine. Un smile (ailes hautes des deux côtés) = queues épaisses des deux côtés (*kurtosis*).

### Mesures standard

- **ATM vol** : niveau.
- **Skew** : vol(90 %) − vol(110 %), ou pente $\partial\sigma/\partial\ln K$.
- **Risk reversal 25Δ** (FX) : vol(call 25Δ) − vol(put 25Δ) → direction du skew.
- **Butterfly 25Δ** : ½[vol(call 25Δ) + vol(put 25Δ)] − vol ATM → courbure des ailes.

## 5. La structure par terme

Vol ATM en fonction de la maturité. En temps calme : **croissante** (contango de vol, la vol courte est basse). En crise : **décroissante** (la vol courte explose). La variance totale $w(T) = \sigma^2(T)\,T$ doit être **croissante** en $T$, sinon arbitrage calendaire. La **vol forward** entre $T_1$ et $T_2$ :

$$\sigma_{fwd}^2 = \frac{\sigma_2^2 T_2 - \sigma_1^2 T_1}{T_2 - T_1}$$

**Exemple (événement)** : straddle 7 jours à 60 % de vol la veille de résultats, vol 6 jours après l'annonce à 30 %. Vol implicite de la seule journée de l'annonce :
$$\sigma_{event} = \sqrt{\frac{0{,}6^2 \times 7 - 0{,}3^2 \times 6}{1}} \approx 140{,}7\,\% \text{ annualisée} \Rightarrow \text{move pricé} \approx 140{,}7\,\%/\sqrt{365} = 7{,}4\,\%$$
(voir l'étude de cas « vol crush », module 11).

## 6. La surface de volatilité et ses contraintes

Surface $\sigma(K, T)$ : smile pour chaque maturité + structure par terme. Elle doit être **sans arbitrage** (module 02) :

1. **Papillon** : $C(K)$ convexe en $K$ ⇔ densité risque-neutre ≥ 0.
2. **Calendaire** : variance totale $w(k, T)$ croissante en $T$ (à moneyness forward fixée).
3. Ailes au plus linéaires en variance totale (formule des moments de **Roger Lee**).

### Paramétrisation SVI (Gatheral, 2004) — le standard des desks equity

$$w(k) = a + b\left[\rho(k - m) + \sqrt{(k-m)^2 + s^2}\right], \qquad k = \ln(K/F)$$

| Paramètre | Rôle |
|---|---|
| $a$ | Niveau de variance |
| $b$ | Pente des ailes (≥ 0) |
| $\rho$ | Asymétrie / skew ($-1 < \rho < 1$, négatif en equity) |
| $m$ | Translation horizontale |
| $s$ | Courbure ATM (> 0) |

Contrôle de l'arbitrage papillon : la fonction $g(k)$ de Gatheral doit rester ≥ 0 (`svi_butterfly_density`).

### Densité risque-neutre (Breeden-Litzenberger, 1978)

$$q(K) = e^{rT}\frac{\partial^2 C}{\partial K^2}$$

**Intuition** : un papillon très serré centré en $K$ paie « 1 si $S_T = K$ ». Son prix est la probabilité (actualisée) de finir en $K$. → `breeden_litzenberger`.

## 7. Dynamique du smile : quand le spot bouge, que devient la vol ?

| Règle | Hypothèse | Conséquence sur le delta |
|---|---|---|
| **Sticky strike** | La vol de chaque strike reste fixe | Delta = delta BS |
| **Sticky moneyness / delta** | Le smile se translate avec le spot | Delta = delta BS (en moneyness) |
| **Vol locale** (module 15) | Le smile se déplace « à l'envers » | Delta **plus faible** que BS en equity |

En equity, la réalité est entre les deux : quand le marché baisse, la vol ATM monte. Le **delta ajusté du skew** (*smile-adjusted delta*) : $\Delta_{adj} = \Delta_{BS} + \mathcal{V}\,\frac{\partial\sigma}{\partial S}$. Avec un skew négatif et un call, $\partial\sigma_{ATM}/\partial S < 0$ ⇒ on couvre **moins** d'actions que BS ne le dit.

## 8. Interprétation trading

- **Vendre de la vol** (straddles, strangles, iron condors) = récolter la prime de risque de vol, avec un risque de queue (krach).
- **Le skew coûte cher** : acheter des puts OTM pour se couvrir paie une vol plus haute que l'ATM. Alternatives : **put spreads** (on revend un put plus bas, donc de la vol encore plus chère : le skew finance une partie de la protection) ; **collars** (le put acheté se paie avec un call vendu, mais à cause du skew le call vendu a une vol plus basse que le put acheté : un collar « zéro coût » impose un plafond assez proche) ; puts sur indice plutôt que sur actions individuelles.
- **Trader le skew** : risk reversals (vanna), *skew trades* entre deux strikes delta-hedgés.
- **Trader la structure par terme** : calendar spreads.

## 9. Couverture

- Vol implicite : on couvre le **vega par maturité** avec des options ATM de même échéance ou des var swaps.
- Skew : on couvre la **vanna** avec des risk reversals ; la convexité de vol (**volga**) avec des butterflies.
- Réalisé vs implicite : c'est le delta-hedging qui « transforme » la position en pari sur la vol réalisée (module 10).

## 10. En Python

```python
from optionslab.implied_vol import implied_vol
from optionslab.volatility import close_to_close, garch11_fit, svi_fit, svi_raw
import numpy as np
print(implied_vol(10.0, 100, 100, 1, 0.03))                 # 0.2152
k = np.linspace(-0.4, 0.4, 17); w = svi_raw(k, 0.015, 0.12, -0.6, 0.03, 0.12)
print(svi_fit(k, w))                                         # recalibre les 5 paramètres
```

## 11. Questions d'entretien

1. **Différence entre vol implicite et vol historique ?** → Section 1.
2. **Pourquoi y a-t-il un skew sur les indices actions ?** → Demande de protection, risque de krach (sauts), corrélation négative spot/vol (effet de levier).
3. **Vol 25 %, quel move quotidien typique ?** → 25/16 ≈ 1,56 %.
4. **Qu'est-ce qu'un risk reversal 25 delta ?** → Long call 25Δ / short put 25Δ ; sa cote en vol mesure le skew.
5. **Comment détecter un arbitrage sur une surface de vol ?** → Butterflies de prix négatif (densité < 0), variance totale décroissante en maturité.
6. **Qu'est-ce que la vol forward ?** → La vol implicite entre deux dates futures : $\sqrt{(w_2 - w_1)/(T_2 - T_1)}$.
7. **Sticky strike vs sticky delta ?** → Section 7.
8. **Que fait la vol implicite d'une action après la publication de ses résultats ?** → Elle s'effondre (*vol crush*) : l'incertitude de l'événement est résolue.

## Pour aller plus loin

- Hull, ch. 20 (courbes de volatilité), ch. 23 (estimation des volatilités, EWMA, GARCH).
- Bouzoubaa & Osseiran, ch. 4 (volatilité, surface, modèles de volatilité), ch. 6.5 (absence d'arbitrage de la surface).
- Kakushadze & Serur, §7 (la volatilité comme classe d'actifs).
