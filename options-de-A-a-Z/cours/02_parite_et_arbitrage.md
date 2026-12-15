# Module 02 — Bornes d'arbitrage, parité call-put et exercice anticipé

> **Objectif** : savoir ce qu'une option **ne peut pas** valoir, sans aucun modèle. Tout ce module repose sur une seule hypothèse : **pas d'arbitrage** (pas de gain sans risque et sans mise).
> **Code** : `optionslab/black_scholes.py` (`put_call_parity_gap`), `optionslab/implied_vol.py` (`price_bounds`), stratégies `conversion`, `reversal`, `long_box`.

---

## 1. Intuition : le principe de non-arbitrage

> Deux portefeuilles qui ont **le même payoff dans tous les états du monde** à la date $T$ doivent avoir **le même prix aujourd'hui**.

Sinon, on achète le moins cher, on vend le plus cher, et on encaisse la différence sans risque. Les arbitragistes (desks de *delta one*, de *conversion/reversal*) font disparaître ces écarts en quelques secondes.

Notations : $S$ spot, $K$ strike, $T$ maturité (années), $r$ taux sans risque continu (/an), $q$ dividende continu (/an), $C,P$ prix du call et du put européens, $c_{am}, p_{am}$ américains.

## 2. La parité call-put (européenne)

### Schéma

```
  Portefeuille A : 1 call K  +  cash K e^{-rT}         Portefeuille B : 1 put K  +  1 action (e^{-qT})
  À l'échéance :                                         À l'échéance :
    si S_T > K : (S_T - K) + K = S_T                       si S_T > K : 0 + S_T = S_T
    si S_T < K :     0     + K = K                         si S_T < K : (K - S_T) + S_T = K
  => payoff max(S_T, K)                                  => payoff max(S_T, K)
```

Même payoff ⇒ même prix :

$$\boxed{C - P = S\,e^{-qT} - K\,e^{-rT}}$$

| Terme | Signification | Unité |
|---|---|---|
| $C - P$ | Prix d'un **forward synthétique** (long call + short put) | € |
| $S e^{-qT}$ | Valeur aujourd'hui de l'action livrée en $T$, **sans** les dividendes d'ici là | € |
| $K e^{-rT}$ | Valeur actualisée du strike payé en $T$ | € |

**Lecture trader** : long call + short put de même strike = **forward au prix $K$**. C'est pour ça que sur un desk on dit « le call et le put au même strike, c'est la même option, au delta près ». Les teneurs de marché cotent la **même vol implicite** pour le call et le put de même strike (sinon arbitrage).

### Exemple numérique

$S = 100$, $K = 100$, $T = 1$, $r = 3\,\%$, $q = 0$, vol 20 %. Black-Scholes donne $C = 9{,}4134$ et $P = 6{,}4580$.

$$C - P = 2{,}9554 \qquad S - Ke^{-rT} = 100 - 100e^{-0{,}03} = 2{,}9554 \;✓$$

### Arbitrage si la parité est violée

Supposons que le marché cote $C = 10{,}00$ (et $P = 6{,}4580$). Alors $C - P = 3{,}542 > 2{,}955$ : le call est **trop cher** par rapport au put.

**Conversion** : vendre le call (+10,00), acheter le put (−6,458), acheter l'action (−100), emprunter 97,045 (= $Ke^{-rT}$).
À l'échéance, quel que soit $S_T$, on détient (action + put − call) = exactement $K = 100$, qui rembourse l'emprunt. Gain immédiat : 10 − 6,458 − 100 + 97,045 = **+0,587 €** par action, sans risque.

L'opération inverse (call trop bon marché) s'appelle un **reversal**. Elles sont codées dans `CATALOG["conversion"]` et `CATALOG["reversal"]`.

> **Risques réels d'une conversion** : dividende différent de l'anticipé (*dividend risk*), coût de l'emprunt de titres (*repo/borrow*), exercice anticipé des américaines, *pin risk* à l'échéance (module 11). C'est pour ça que la parité « de marché » intègre le repo : $q$ devient $q + \text{coût d'emprunt}$.

## 3. La « box » : un prêt déguisé

Bull call spread (K1, K2) + bear put spread (K1, K2) = payoff **certain** de $K_2 - K_1$.

$$\text{Box}(K_1,K_2) = (K_2 - K_1)\,e^{-rT}$$

Exemple : $K_1 = 90$, $K_2 = 110$, $r = 5\,\%$, $T = 1$ → box = 20 × e^{−0,05} = **19,0246** (vérifié dans `tests/test_optionslab.py`). Les box spreads servent à **emprunter / prêter implicitement** sur les marchés d'options et révèlent le taux implicite du marché.

## 4. Bornes de prix (sans modèle)

### Call européen

$$\max\left(S e^{-qT} - K e^{-rT},\, 0\right) \;\le\; C \;\le\; S e^{-qT}$$

- **Borne haute** : un call ne peut pas valoir plus que l'action (il donne au mieux l'action, en payant $K$ en plus).
- **Borne basse** : le call vaut au moins le forward (parité avec $P \ge 0$), et au moins 0 (c'est un droit).

### Put européen

$$\max\left(K e^{-rT} - S e^{-qT},\, 0\right) \;\le\; P \;\le\; K e^{-rT}$$

Exemple : call ATM 1 an ci-dessus → borne basse 2,9554, prix 9,4134, borne haute 100. **Un prix hors de ces bornes n'a pas de vol implicite** : `implied_vol` lève une erreur dans ce cas.

### Monotonie et convexité en strike (contraintes de la surface de vol)

1. $C(K)$ **décroît** avec $K$, et $-e^{-rT} \le \frac{\partial C}{\partial K} \le 0$ → sinon un **call spread** a un prix négatif ou supérieur à son payoff max.
2. $C(K)$ est **convexe** en $K$ → sinon un **butterfly** (+1 K1, −2 K2, +1 K3) a un prix négatif alors que son payoff est ≥ 0.
3. $C(K, T)$ **croît** avec $T$ (à forward constant) → sinon arbitrage **calendaire**.

Ces trois conditions sont exactement ce qui rend une **surface de vol implicite sans arbitrage** (module 07). La convexité en $K$ donne même la densité risque-neutre : $q(K) = e^{rT}\,\partial^2 C / \partial K^2$ (Breeden-Litzenberger).

## 5. L'exercice anticipé (options américaines)

### Call américain sans dividende : ne jamais exercer avant l'échéance

Pourquoi ? Exercer en $t$ rapporte $S - K$. Mais garder l'option vaut au moins $S - Ke^{-r(T-t)} > S - K$ (borne basse). **Exercer, c'est jeter la valeur temps ET payer $K$ trop tôt (perte d'intérêts).** Mieux vaut vendre le call ou vendre l'action à découvert.

⇒ $c_{am} = C$ (vérifié dans les tests : l'arbre CRR donne le même prix).

**Exception : les dividendes.** Juste avant un détachement important, le call américain très ITM peut être exercé pour toucher le dividende (le spot va baisser du dividende, l'option non protégée aussi). Règle : exercer la veille si le dividende $D > K\left(1 - e^{-r\,\delta t}\right) + \text{valeur temps restante}$.

### Put américain : l'exercice anticipé peut être optimal

Un put très ITM (action proche de 0) : le gain maximum est $K$. En exerçant tout de suite, on touche $K$ **maintenant** et on place ce cash au taux $r$. Attendre ne peut presque plus rien rapporter. Donc $p_{am} > P$ quand $r > 0$.

Exemple (module 03) : put 100/100/1 an/$r$ = 5 %/vol 20 % → européen **5,5735**, américain **6,0888** : la prime d'exercice anticipé vaut 0,52 €.

### Bornes américaines

$$S - K \le c_{am} - p_{am} \le S - K e^{-rT} \quad (q=0)$$

## 6. Synthétiques : tout se fabrique avec le reste

En réarrangeant la parité :

| Synthétique | Construction | Usage |
|---|---|---|
| Action longue | long call + short put + cash $Ke^{-rT}$ | Exposition sans acheter le titre |
| Call | long put + long action − emprunt | Transformer une protective put en call |
| Put | long call + short action + prêt | Put quand le put est illiquide |
| Forward | long call − put même $K$ | *Combo* coté en « delta 100 » |
| Covered call | **= short put** (même $K$) + cash | Même profil, pas de capital immobilisé |

> **Question piège d'entretien** : « Un covered call et un short put de même strike ont-ils le même risque ? » → Oui (même payoff à la parité près, même delta, même gamma, même vega). Ce qui diffère : le financement, le dividende reçu, et le traitement fiscal/réglementaire.

## 7. Interprétation trading et couverture

- Les **market makers** vérifient la parité en continu : c'est le premier filtre d'une mauvaise donnée de marché.
- La parité donne le **forward implicite** : $F = K + e^{rT}(C - P)$ pour le strike ATM. C'est ainsi que les desks extraient **le dividende implicite** ou le **repo implicite** des prix d'options (*implied dividend*).
- Une conversion se couvre d'elle-même (risque nul au premier ordre) ; le résidu est le risque de dividende, de taux et de *pin*.

## 8. En Python

```python
from optionslab.black_scholes import bs_price, put_call_parity_gap
C, P = 10.00, bs_price(100, 100, 1, 0.03, 0.2, option="put")
gap = put_call_parity_gap(C, P, 100, 100, 1, 0.03)
print(f"Écart de parité : {gap:+.4f} -> {'conversion' if gap > 0 else 'reversal'}")
```

## 9. Questions d'entretien

1. **Démontre la parité call-put en 30 secondes.** → Deux portefeuilles, même payoff $\max(S_T, K)$, donc même prix (section 2).
2. **Pourquoi n'exerce-t-on jamais un call américain sans dividende avant l'échéance ?** → On perd la valeur temps et les intérêts sur $K$ ; la borne basse $S - Ke^{-r(T-t)}$ est au-dessus de la valeur d'exercice.
3. **Le call 100 cote 9 et le call 105 cote 10 (même échéance). Que fais-tu ?** → Arbitrage : acheter le 100, vendre le 105 (call spread acheté à crédit de 1 €). Payoff toujours ≥ 0. Gain sans risque ≥ 1 €.
4. **Comment trouver le dividende implicite avec des options ?** → Parité au strike ATM : $S e^{-qT} = C - P + Ke^{-rT}$ ⇒ on en déduit $q$ (ou le dividende discret actualisé).
5. **Calls 90 à 12, 100 à 6, 110 à 1. Arbitrage ?** → Butterfly 90/100/110 : 12 − 2×6 + 1 = **1 > 0** : OK. Si le call 100 cotait 7 : 12 − 14 + 1 = −1 < 0 → on reçoit 1 € pour un payoff ≥ 0 : arbitrage (violation de convexité).

## Pour aller plus loin

- Hull, ch. 11 (propriétés des options sur actions : bornes, parité, exercice anticipé).
- Kakushadze & Serur, §2.10-2.11 (forwards synthétiques), §2.52 (long box).
- Bouzoubaa & Osseiran, ch. 3.3 (parité et options synthétiques), ch. 6.5 (absence d'arbitrage de la surface).
