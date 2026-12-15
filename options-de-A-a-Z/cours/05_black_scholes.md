# Module 05 — Le modèle de Black-Scholes-Merton, paramètre par paramètre

> **Objectif** : savoir dériver, écrire, calculer et **lire** la formule de Black-Scholes, et l'adapter aux dividendes, aux futures (Black-76) et au change (Garman-Kohlhagen).
> **Code** : `optionslab/black_scholes.py` · **Figure** : `figures/02_valeur_temps.png`

---

## 1. Intuition

Black-Scholes, c'est l'arbre binomial avec une infinité de pas. Le prix d'un call est ce que coûte de **fabriquer** son payoff en détenant à chaque instant $\Delta$ actions financées à crédit. Si tout se passe comme le modèle le suppose (vol constante, trading continu, pas de frais), cette fabrication est **parfaite**.

## 2. Hypothèses (et ce qu'elles coûtent dans la vraie vie)

| Hypothèse | Réalité | Conséquence / module |
|---|---|---|
| GBM, vol constante | La vol varie, saute, dépend du strike | Smile, surface de vol (07), modèles avancés (15) |
| Taux et dividendes connus | Incertains | Risque de rho, de dividende |
| Trading continu, sans frais | Discret, avec spread | Erreur de couverture (10), coûts |
| Pas de sauts | Krachs, résultats d'entreprise | Skew, prime des puts OTM |
| Vente à découvert libre | Coût d'emprunt (*repo*) | $q$ effectif = dividende + repo |

Le modèle est « faux » mais **universel** : tout le marché cote en vol implicite BS. C'est une **convention de cotation** autant qu'un modèle.

## 3. L'EDP de Black-Scholes (d'où vient la formule)

Portefeuille : 1 option $V$, $-\Delta$ actions avec $\Delta = \partial V/\partial S$. Par Itô (module 04), son accroissement n'a plus de terme aléatoire : il est **sans risque**, donc rapporte le taux $r$. On obtient :

$$\boxed{\frac{\partial V}{\partial t} + (r - q)\,S\,\frac{\partial V}{\partial S} + \frac{1}{2}\sigma^2 S^2 \frac{\partial^2 V}{\partial S^2} - rV = 0}$$

En grecques : $\Theta + (r-q)S\Delta + \frac{1}{2}\sigma^2S^2\Gamma = rV$. **Cette identité est testée numériquement** dans `tests/test_optionslab.py::test_bs_pde_theta_gamma_identity`.

Remarque : $\mu$ (le rendement espéré) a disparu. Deux investisseurs en désaccord total sur la tendance tombent d'accord sur le prix, s'ils sont d'accord sur la vol.

## 4. La formule

$$\boxed{C = S\,e^{-qT}N(d_1) - K\,e^{-rT}N(d_2) \qquad P = K\,e^{-rT}N(-d_2) - S\,e^{-qT}N(-d_1)}$$

$$d_1 = \frac{\ln(S/K) + \left(r - q + \frac{\sigma^2}{2}\right)T}{\sigma\sqrt{T}}, \qquad d_2 = d_1 - \sigma\sqrt{T}$$

### Chaque paramètre

| Symbole | Nom | Unité | Effet sur le call | Effet sur le put | Pourquoi |
|---|---|---|---|---|---|
| $S$ | Spot | € | ↑ | ↓ | Le call donne le droit d'acheter quelque chose qui vaut plus |
| $K$ | Strike | € | ↓ | ↑ | Payer plus cher pour acheter |
| $T$ | Maturité | années | ↑ (presque toujours) | ↑ (souvent) | Plus de temps = plus d'incertitude = plus d'optionalité |
| $\sigma$ | Volatilité | /√an | ↑ | ↑ | Le payoff est convexe : on profite des gros mouvements, on est protégé des mauvais |
| $r$ | Taux sans risque | /an | ↑ | ↓ | Le strike payé plus tard vaut moins aujourd'hui ; le forward monte |
| $q$ | Dividende / taux étranger | /an | ↓ | ↑ | Le dividende fait baisser le spot sans profiter au détenteur d'option |

### Chaque terme

| Terme | Lecture |
|---|---|
| $N(\cdot)$ | Fonction de répartition de la loi normale centrée réduite : $N(x) = P(Z \le x)$ |
| $\ln(S/K)$ | Moneyness en log : > 0 si ITM pour un call |
| $\sigma\sqrt{T}$ | **Vol totale** sur la vie de l'option (écart-type du log-rendement jusqu'à $T$) |
| $d_2$ | Nombre d'écarts-types dont le log-forward dépasse le log-strike, corrigé de convexité |
| $N(d_2)$ | **Probabilité risque-neutre d'exercice** : $\mathbb{Q}(S_T > K)$ |
| $N(d_1)$ | **Delta** du call (avec $q=0$) ; aussi probabilité d'exercice sous la mesure « action » |
| $S e^{-qT} N(d_1)$ | Valeur de l'action reçue si exercice |
| $K e^{-rT} N(d_2)$ | Valeur actualisée du strike payé si exercice |

> **Lecture en une phrase** : *le call vaut ce que tu recevras (l'action, pondérée) moins ce que tu paieras (le strike actualisé, pondéré par la probabilité de devoir le payer).*

### Écriture en forward (celle des desks)

Avec $F = S e^{(r-q)T}$ :

$$C = e^{-rT}\left[F\,N(d_1) - K\,N(d_2)\right], \qquad d_{1,2} = \frac{\ln(F/K) \pm \frac{1}{2}\sigma^2 T}{\sigma\sqrt{T}}$$

Tout ne dépend que du **forward**, du **strike**, de la **vol totale** $\sigma\sqrt{T}$ et du **facteur d'actualisation**. C'est la forme à retenir : elle s'applique telle quelle aux futures, au change, aux taux.

## 5. Exemple numérique complet (à refaire à la main)

$S = 100$, $K = 100$, $T = 1$, $r = 3\,\%$, $q = 0$, $\sigma = 20\,\%$.

1. $\sigma\sqrt{T} = 0{,}20$
2. $d_1 = [\ln(1) + (0{,}03 + 0{,}02) \times 1]/0{,}20 = 0{,}05/0{,}20 =$ **0,2500**
3. $d_2 = 0{,}25 - 0{,}20 =$ **0,0500**
4. $N(d_1) = 0{,}5987$, $N(d_2) = 0{,}5199$
5. $C = 100 \times 0{,}5987 - 100\,e^{-0{,}03} \times 0{,}5199 = 59{,}87 - 50{,}46 =$ **9,4134 €**
6. $P = C - (S - Ke^{-rT}) = 9{,}4134 - 2{,}9554 =$ **6,4580 €**

Interprétations :
- Probabilité risque-neutre de finir ITM : **52 %**. Delta : **0,60**.
- Avec un dividende de 2 % : le call tombe à **8,2663 €** (forward plus bas).
- Exemple de référence de Hull ($S = 42$, $K = 40$, $r = 10\,\%$, $\sigma = 20\,\%$, $T = 0{,}5$) : call **4,76**, put **0,81** (vérifié dans les tests).

### Approximation ATM de tête

$$C_{ATM} \approx 0{,}4 \times S \times \sigma\sqrt{T} \qquad (0{,}4 \approx 1/\sqrt{2\pi})$$

Call 1 an, vol 20 %, $S = 100$, $r = 0$ : $0{,}4 \times 100 \times 0{,}2 = 8{,}00$ contre **7,97** exact. Indispensable en entretien et sur un desk pour vérifier un prix en 2 secondes. Un straddle ATM vaut donc ≈ $0{,}8\,S\sigma\sqrt{T}$ : c'est le **mouvement attendu** pricé par le marché.

## 6. Valeur temps

![Valeur temps](../figures/02_valeur_temps.png)

Le prix BS est toujours au-dessus de la valeur intrinsèque (pour un call sans dividende). L'écart, la **valeur temps**, est maximal à la monnaie et s'écrase vers l'échéance — de plus en plus vite pour une option ATM (en $\sqrt{T}$).

## 7. Les cousins de Black-Scholes

### Black (1976) : options sur futures et forwards

Un future ne coûte rien à acheter : son drift risque-neutre est nul. On remplace $S e^{-qT}$ par $F e^{-rT}$ :

$$C = e^{-rT}\left[F N(d_1) - K N(d_2)\right]$$

Usage : options sur Bund, Brent, or, futures SOFR/Euribor ; caps/floors ; swaptions (en remplaçant $e^{-rT}$ par l'annuité). Exemple : $F = 100$, $K = 100$, $T = 1$, $r = 3\,\%$, $\sigma = 20\,\%$ → **7,7301**.

### Garman-Kohlhagen (1983) : options de change

La devise étrangère rapporte le taux étranger $r_f$ : elle se comporte comme une action à dividende $q = r_f$.

$$C = S\,e^{-r_f T}N(d_1) - K\,e^{-r_d T}N(d_2)$$

Exemple : EURUSD = 1,08, call EUR / put USD strike 1,10, 6 mois, $r_{USD} = 4{,}5\,\%$, $r_{EUR} = 2{,}5\,\%$, vol 8 % → **0,01996 USD par EUR** (≈ 1,85 % du nominal EUR). En FX, on cote en vol et en **delta** (25-delta risk reversal, 25-delta butterfly).

### Dividendes discrets

Pour une action qui verse un dividende $D$ en $t_D < T$ : on retire du spot la valeur actualisée des dividendes, $S^* = S - De^{-rt_D}$, puis on applique BS avec $S^*$ (approximation standard, Hull ch. 15).

## 8. Interprétation trading

- **Le seul paramètre non observable est $\sigma$.** Tous les autres se lisent sur un écran. Donc le marché **cote $\sigma$** : c'est la vol implicite (module 07).
- **Un trader d'options ne parie pas sur le prix mais sur la vol.** Acheter une option à 20 % de vol, c'est parier que l'action « bougera plus que 20 % annualisés » sur la vie de l'option (si on la couvre en delta).
- La formule donne aussi la **recette de couverture** : détenir $e^{-qT}N(d_1)$ actions par call vendu.

## 9. Couverture

Vendeur du call ATM 1 an ci-dessus (100 calls × quotité 100) : il encaisse 94 134 € et achète $0{,}5987 \times 10\,000 = 5\,987$ actions. Il réajuste chaque jour selon le nouveau delta. Si la vol réalisée est 20 %, le coût total de la couverture ≈ la prime encaissée.

## 10. En Python

```python
from optionslab.black_scholes import bs_price, d1_d2, N, black76_price, garman_kohlhagen_price
d1, d2 = d1_d2(100, 100, 1, 0.03, 0.2)
print(d1, d2, N(d1), N(d2))                              # 0.25 0.05 0.5987 0.5199
print(bs_price(100, 100, 1, 0.03, 0.2))                  # 9.4134
print(garman_kohlhagen_price(1.08, 1.10, 0.5, 0.045, 0.025, 0.08))
```

## 11. Questions d'entretien

1. **Écris la formule de BS et explique chaque terme.** (Section 4.)
2. **Que représente $N(d_2)$ ? Et $N(d_1)$ ?** → Probabilité risque-neutre d'exercice ; delta (et probabilité d'exercice sous la mesure action).
3. **Prix approximatif d'un call ATM 3 mois, vol 30 %, spot 50 ?** → $0{,}4 \times 50 \times 0{,}3 \times 0{,}5 = 3$ €.
4. **Pourquoi le prix d'un call augmente-t-il avec la vol alors qu'une vol élevée peut faire baisser l'action ?** → Asymétrie : les pertes sont bornées à la prime, les gains non. Plus de dispersion = plus d'espérance du payoff convexe.
5. **Un call peut-il baisser quand $T$ augmente ?** → Oui pour un call européen très ITM avec de gros dividendes (le forward baisse avec $T$), ou un put européen très ITM avec des taux élevés.
6. **Pourquoi utilise-t-on le modèle de Black pour les options sur futures ?** → Le future a un drift nul sous $\mathbb{Q}$ (il ne coûte rien) : c'est BS avec $q = r$.
7. **Quelle est l'hypothèse la plus fausse de BS ?** → La vol constante (et l'absence de sauts) : d'où le smile.

## Pour aller plus loin

- Hull, ch. 15 (le modèle de Black, Scholes et Merton), ch. 17 (options sur indices et devises), ch. 18 (options sur futures).
- Bouzoubaa & Osseiran, ch. 3.4-3.7.
