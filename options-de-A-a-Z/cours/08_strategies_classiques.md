# Module 08 — Les stratégies d'options : version LONG et version SHORT

> **Objectif** : connaître chaque stratégie classique dans ses deux sens (acheteur / vendeur), savoir la construire, calculer ses points morts, son gain et sa perte max, lire ses grecques, et savoir **quand** l'utiliser.
> **Code** : `optionslab/strategies.py` (`CATALOG`, 60+ stratégies) · **Figure** : `figures/07_strategies_classiques.png`
> **Source principale** : Kakushadze & Serur, *151 Trading Strategies*, §2 (57 stratégies d'options avec formules de payoff) ; Hull ch. 12 ; Bouzoubaa & Osseiran ch. 6.

---

## 0. Méthode : comment lire n'importe quelle stratégie

1. **Additionner les payoffs** des jambes (tout est linéaire).
2. **Pentes** : à gauche de tous les strikes, pente = −(nombre net de puts longs) + (actions) ; à droite, pente = (nombre net de calls longs) + (actions). Chaque strike change la pente de ± quantité.
3. **Prime nette** : débit (on paie, en général long vol) ou crédit (on encaisse, en général short vol).
4. **Grecques** = somme des grecques. Le signe du **gamma** dit si on est acheteur ou vendeur de mouvement ; celui du **vega** si on est acheteur ou vendeur de vol implicite ; le **theta** est de signe opposé au gamma.

**Règle d'or LONG vs SHORT** : chaque stratégie a son image miroir. Le short est l'exact opposé du long : mêmes points morts, gain max ↔ perte max, toutes les grecques changent de signe. Ce qui change en pratique : **le vendeur porte un risque de queue et une marge**, l'acheteur paie du theta.

**Convention des exemples chiffrés** : $S_0 = 100$, écart de strikes $w = 5$ (donc strikes 90, 95, 100, 105, 110), $T = 3$ mois, $r = 3\,\%$, vol 20 %. Grecques par unité (vega par point de vol, theta par jour). P&L à l'échéance (prime non capitalisée).

![Stratégies](../figures/07_strategies_classiques.png)

---

## 1. Les positions simples

### 1.1 Long call / Short call

| | **Long call** (K = 100) | **Short call** |
|---|---|---|
| Construction | Acheter 1 call | Vendre 1 call |
| Payoff | $(S_T - K)^+$ | $-(S_T - K)^+$ |
| Prime | −4,36 (débit) | +4,36 (crédit) |
| Point mort | $K + C$ = 104,36 | 104,36 |
| Gain max | Illimité | La prime (4,36) |
| Perte max | La prime | **Illimitée** |
| Grecques | Δ +0,55, Γ +, V +, Θ −0,026/j | opposées |
| Vue | Haussier fort, ou hausse de vol | Neutre/baissier, vol trop chère |

**Desk** : le short call nu est rare chez un particulier (marge énorme) ; un teneur de marché vend des calls en permanence mais les couvre en delta.

### 1.2 Long put / Short put

| | **Long put** (K = 100) | **Short put** |
|---|---|---|
| Payoff | $(K - S_T)^+$ | $-(K - S_T)^+$ |
| Point mort | $K - P$ | $K - P$ |
| Gain max | $K - P$ (si l'action tombe à 0) | La prime |
| Perte max | La prime | $K - P$ |
| Vue | Baissier ou assurance | Haussier modéré : « je veux bien acheter à $K - P$ » |

**Desk** : le short put est l'équivalent d'un **covered call** (parité, module 02). Les gérants « vendent des puts » pour entrer sur un titre à meilleur prix.

---

## 2. Couvertures avec l'action

### 2.1 Covered call (achat-écriture) / Covered put

| | **Covered call** | **Covered put** |
|---|---|---|
| Construction | Long action + short call OTM (105) | Short action + short put OTM (95) |
| Équivalent | = short put 105 + cash | = short call 95 − cash |
| Prime / coût | Coût 97,69 (100 − 2,31 de prime) | |
| Point mort | 97,69 | |
| Gain max | $K - S_0 + C$ = 7,31 | |
| Perte max | 97,69 (action à 0) | Illimitée |
| Grecques | Δ +0,64, Γ −, V −, Θ + | |
| Vue | Neutre à légèrement haussier, générer du rendement | Neutre à légèrement baissier |

**Kakushadze & Serur §2.2** : le covered call est la stratégie « income » par excellence. Elle **plafonne** la hausse en échange d'un coussin à la baisse égal à la prime. Les fonds « buy-write » (indice BXM) systématisent cette stratégie.

### 2.2 Protective put / Protective call (assurance)

| | **Protective put** | **Protective call** |
|---|---|---|
| Construction | Long action + long put OTM (95) | Short action + long call OTM |
| Équivalent | = long call 95 + cash | = long put − cash |
| Coût | 101,67 (100 + 1,67) | |
| Point mort | 101,67 | |
| Perte max | $S_0 + P - K$ = 6,67 | Bornée |
| Gain max | Illimité | $S_0 - P$ |
| Vue | Haussier mais peur d'un krach | Short qui craint un squeeze |

### 2.3 Collar (tunnel) / Reverse collar

| | **Collar** | **Reverse collar** |
|---|---|---|
| Construction | Long action + long put 95 + short call 105 | Short action + short put + long call |
| Coût | ≈ 99,36 (put payé par le call, quasi zéro coût) | |
| Gain max | 5,64 | |
| Perte max | 4,36 | |
| Vue | Protéger une plus-value à coût nul en renonçant à la hausse au-delà de 105 | |

**Desk** : très utilisé par les dirigeants détenant des actions de leur société et par les trésoriers (*zero-cost collar* en change : achat de put EUR / vente de call EUR). À cause du **skew**, le call vendu a une vol plus basse que le put acheté → pour un collar à coût nul, le plafond est plus proche du spot que le plancher.

---

## 3. Les spreads verticaux (même échéance, strikes différents)

Quatre stratégies, deux vues, deux façons de les monter :

| | Débit (on paie) | Crédit (on encaisse) |
|---|---|---|
| **Haussier** | Bull **call** spread : +C(100) −C(105) | Bull **put** spread : −P(100) +P(95) |
| **Baissier** | Bear **put** spread : +P(100) −P(95) | Bear **call** spread : −C(100) +C(105) |

### 3.1 Bull call spread (long) / Bear call spread (son short)

$$f_T = (S_T - K_1)^+ - (S_T - K_2)^+ - D, \quad S^* = K_1 + D, \quad G_{max} = K_2 - K_1 - D, \quad P_{max} = D$$

Exemple (100/105) : débit $D$ = 2,05 ; point mort **102,05** ; gain max **2,95** ; perte max **2,05**. Δ +0,19 ; vega quasi nul (+0,011).

Le **bear call spread** est exactement la position opposée : crédit 2,05, gain max 2,05, perte max 2,95.

### 3.2 Bear put spread (long) / Bull put spread (son short)

Exemple (95/100) : débit 1,94 ; point mort **98,06** ; gain max **3,06** ; perte max 1,94.

**Pourquoi des spreads plutôt qu'une option sèche ?**
1. **Moins cher** : on revend la partie de l'upside qu'on ne croit pas atteignable.
2. **Neutralise la vol** : on achète et on vend de la vol → vega faible. On parie sur la **direction**, pas sur la vol.
3. **Profite du skew** : un put spread vend un put OTM dont la vol est plus haute (prime plus chère) → protection moins coûteuse.

**Debit vs credit** : à strikes identiques, le bull call spread et le bull put spread ont **exactement le même payoff** à un montant de cash près (parité). Choix pratique : liquidité, dividendes, risque d'assignation anticipée sur les américaines.

---

## 4. Les synthétiques et le risk reversal

### 4.1 Forward synthétique long / court

+C(K) −P(K) : payoff $S_T - K$, delta ≈ 1, gamma et vega ≈ 0 (s'annulent). Sert à prendre une exposition « delta one » sur le marché des options, ou à arbitrer la parité.

### 4.2 Risk reversal long (long combo) / short combo

| | **Risk reversal long** | **Risk reversal short** |
|---|---|---|
| Construction | +C(105) −P(95) | −C(105) +P(95) |
| Coût | +0,64 (quasi nul) | −0,64 |
| Δ | +0,62 | −0,62 |
| Vega | ≈ 0 ATM, mais **vanna** forte | |
| Vue | Haussier, ou **pari sur l'aplatissement du skew** | Baissier, ou protection financée |

**Desk** : en FX et en equity, le risk reversal coté en vol (« 25Δ RR = −3 ») est **la** mesure du skew. Un trader qui pense le skew trop pentu achète le risk reversal **delta-hedgé** : il ne joue plus la direction mais la pente de la vol.

---

## 5. Les stratégies de volatilité pure

### 5.1 Long straddle / Short straddle

$$f_T = (S_T - K)^+ + (K - S_T)^+ - D = |S_T - K| - D$$

| | **Long straddle** (100) | **Short straddle** |
|---|---|---|
| Prime | −7,97 | +7,97 |
| Points morts | **92,03** et **107,97** | idem |
| Gain max | Illimité | 7,97 |
| Perte max | 7,97 | **Illimitée** |
| Grecques | Γ +0,079, V +0,40, Θ −0,044/j | opposées |
| Vue | Gros mouvement (dans n'importe quel sens) ou hausse de vol implicite | Marché calme, vol trop chère |

**Lecture** : le straddle ATM vaut ≈ $0{,}8\,S\,\sigma\sqrt{T}$ = 0,8 × 100 × 0,2 × 0,5 = 8 ✓. C'est le **mouvement absolu attendu** pricé par le marché d'ici l'échéance. Acheter le straddle = parier que le mouvement sera plus grand que ±8 %.

### 5.2 Long strangle / Short strangle

+P(95) +C(105). Moins cher que le straddle (on achète de l'OTM), mais il faut un plus gros mouvement.

| | **Long strangle** | **Short strangle** |
|---|---|---|
| Prime | ≈ −3,98 | +3,98 |
| Points morts | 91,02 / 108,98 | idem |
| Vue | Gros mouvement, budget limité | Range large, encaisser la prime |

### 5.3 Long guts / Short guts

+C(95) +P(105) : un strangle « à l'intérieur », avec deux options ITM. Payoff identique à un strangle + $(K_2 - K_1)$ de cash. Utile quand les options ITM sont plus liquides ou pour des raisons de marge.

### 5.4 Strap et strip (straddles biaisés)

- **Strap** = 2 calls + 1 put ATM : long vol avec biais **haussier**.
- **Strip** = 1 call + 2 puts ATM : long vol avec biais **baissier**.

---

## 6. Papillons, condors : parier sur un niveau ou une zone

### 6.1 Long butterfly / Short butterfly

$$f_T = (S_T - K_1)^+ - 2(S_T - K_2)^+ + (S_T - K_3)^+ - D$$

| | **Long call butterfly** 95/100/105 | **Short butterfly** |
|---|---|---|
| Prime | −0,97 | +0,97 |
| Points morts | 95,97 / 104,03 | idem |
| Gain max | $K_2 - K_1 - D$ = **4,03** (à 100 pile) | 0,97 |
| Perte max | 0,97 | 4,03 |
| Grecques | Γ −, V −, Θ + (près de K2) | opposées |
| Vue | « Le marché finira vers 100 » | « Ça va sortir de la zone » |

**Ratio gain/risque** de 4 pour 1 : c'est le « billet de loterie » préféré des traders pour viser un niveau d'échéance (souvent un gros strike où le *pin risk* attire le spot). Le butterfly est aussi l'instrument de la **convexité de la vol** (volga) et donne la **densité risque-neutre** (Breeden-Litzenberger).

### 6.2 Iron butterfly (vendeur / acheteur)

−P(100) −C(100) +P(95) +C(105) : un short straddle **avec des ailes** achetées. Même profil qu'un long butterfly, monté à crédit. Le vendeur d'iron butterfly encaisse le crédit et a un risque **borné**.

### 6.3 Iron condor (vendeur / acheteur)

| | **Iron condor vendeur** | **Iron condor acheteur** |
|---|---|---|
| Construction | +P(90) −P(95) −C(105) +C(110) | l'inverse |
| Prime | +2,27 (crédit) | −2,27 |
| Points morts | 92,73 / 107,27 | idem |
| Gain max | 2,27 (spot entre 95 et 105) | 2,73 |
| Perte max | $w - \text{crédit}$ = 2,73 | 2,27 |
| Grecques | Γ −0,022, V −0,11, Θ +0,012/j | opposées |
| Vue | Range, vol trop chère | Cassure |

C'est **la** stratégie de vente de vol à risque borné. Danger : les gains sont fréquents et petits, les pertes rares et pleines (profil « ramasser des pièces devant un rouleau compresseur »).

### 6.4 Long condor / Short condor (calls ou puts)

+C(90) −C(95) −C(105) +C(110) : comme l'iron condor mais avec un seul type d'option (débit). Plateau de gain entre 95 et 105.

---

## 7. Ratios et backspreads (convexité asymétrique)

| Stratégie | Construction | Prime | Profil | Vue |
|---|---|---|---|---|
| **Call ratio backspread** (long) | −1 C(100) +2 C(105) | ≈ 0,25 débit | Perte max 5,25 à 105, **gain illimité** au-delà de 110,25 | Forte hausse attendue, ou hausse de vol |
| **Ratio call spread** (son short) | +1 C(100) −2 C(105) | crédit | Gain max à 105, **perte illimitée** à la hausse | Hausse modérée, plafonnée |
| **Put ratio backspread** (long) | −1 P(100) +2 P(95) | | Gain explosif à la baisse | Krach |
| **Ratio put spread** (son short), dit « 1x2 » | +1 P(100) −2 P(90) | 2,39 débit ici | Gain max 7,6 à 90, perte jusqu'à 82,4 si krach | Baisse modérée |

**Leçon de desk** : le **put spread 1x2 vendu** paraît gratuit et sans risque dans un marché calme… jusqu'au krach où les deux puts vendus passent ITM et où la vol explose. Voir la matrice de scénarios du module 11/16.

---

## 8. Calendaires et diagonales (deux maturités)

### 8.1 Long calendar / Short calendar

| | **Long calendar** (K = 100) | **Short calendar** |
|---|---|---|
| Construction | −C(100, 3 mois) +C(100, 6 mois) | l'inverse |
| Prime | ≈ −2,01 (débit) | crédit |
| Grecques | Γ −, **V +**, Θ + | opposées |
| Vue | Spot stable à court terme, vol long terme qui monte ; exploiter le theta plus rapide de l'option courte | Gros mouvement à court terme |

**Pourquoi ça marche** : le theta s'accélère à l'approche de l'échéance ($\propto 1/\sqrt T$). L'option courte vendue perd sa valeur plus vite que la longue achetée. Le calendar est aussi un pari sur la **structure par terme** de la vol (module 07).

### 8.2 Diagonal spread

Calendaire avec strikes différents (ex. −C(105, 3 mois) +C(100, 6 mois)) : ajoute un biais directionnel. Le **« poor man's covered call »** (long call LEAPS ITM + short call court terme OTM) est une diagonale.

---

## 9. Les seagulls (« mouettes »)

| | Construction | Vue |
|---|---|---|
| **Seagull haussier** (short seagull) | −P(95) +C(100) −C(105) : call spread financé par un put vendu | Haussier modéré, coût ≈ 0, risque à la baisse sous 95 |
| **Seagull baissier** (long seagull) | −C(105) +P(100) −P(95) : put spread financé par un call vendu | Baissier modéré, coût ≈ 0 |

Très utilisés en **couverture de change et de matières premières** par les corporates (un importateur achète un call USD spread financé par la vente d'un put USD).

---

## 10. La box (long / short)

+C(95) −C(105) +P(105) −P(95) = payoff certain de 10 → prix 10 × e^{−rT} = 9,925. **Long box = prêter** au taux implicite ; **short box = emprunter**. Utilisée pour du financement et pour détecter des incohérences de parité.

---

## 11. Tableau de décision : quelle stratégie pour quelle vue ?

| Vue sur la direction ↓ / sur la vol → | Vol va **baisser** (vendre de la vol) | Neutre en vol | Vol va **monter** (acheter de la vol) |
|---|---|---|---|
| **Haussier** | Short put, bull put spread, covered call, jade lizard | Bull call spread, risk reversal, seagull | Long call, call backspread, strap |
| **Neutre** | Short straddle/strangle, iron condor, long butterfly, calendar | — | Long straddle/strangle, short butterfly |
| **Baissier** | Short call, bear call spread, covered put, twisted sister | Bear put spread, short risk reversal | Long put, put backspread, strip |

## 12. Interprétation trading et couverture

- **Stratégie ≠ position statique** : un desk delta-hedge ses stratégies. Un straddle couvert en delta devient un pur pari « vol réalisée vs implicite ».
- **Gestion** : on définit avant d'entrer le **gain cible** (ex. 50 % du crédit sur un iron condor), le **stop** (ex. 2× le crédit) et le **délai** (sortir à J-21 pour éviter le gamma de fin de vie).
- **Ajustements** (*rolling*) : quand le spot s'approche d'une jambe vendue, on « roule » (on rachète et on revend plus loin / plus tard) — voir études de cas, module 11.

## 13. En Python

```python
from optionslab.strategies import CATALOG
for name in ["bull_call_spread", "bear_call_spread", "long_straddle", "short_straddle", "iron_condor_short"]:
    s = CATALOG[name](S0=100, w=0.05, T=0.25, r=0.03, sigma=0.20)
    print(s.summary())
# Construire sa propre stratégie
from optionslab.strategies import Strategy, Leg
mine = Strategy("Ma stratégie", [Leg("call", 1, 100, 0.25, 0.2), Leg("put", -2, 90, 0.25, 0.26)], S0=100)
print(mine.summary())
```

## 14. Questions d'entretien

1. **Différence entre un bull call spread et un bull put spread ?** → Même payoff à un cash près ; le premier est à débit, le second à crédit.
2. **Pourquoi acheter un put spread plutôt qu'un put ?** → Moins cher, vega plus faible, on revend la vol chère du skew.
3. **Un client veut se protéger sans payer de prime. Que proposes-tu ?** → Collar zéro coût (ou seagull) ; il renonce à la hausse au-delà du strike du call.
4. **Quels sont les risques d'un short strangle ?** → Gamma négatif (gros move), vega négatif (vol qui monte), risque de queue illimité, appels de marge.
5. **Grecques d'un long butterfly ?** → Short gamma / short vega / long theta près du strike central ; le gamma change de signe loin du centre.
6. **À quoi sert un calendar spread ?** → Exploiter le theta plus rapide du court terme et/ou jouer la pente de la structure par terme.
7. **Qu'est-ce qu'un risk reversal et que mesure sa cote ?** → Call OTM contre put OTM ; sa cote en vol mesure le skew.

## Pour aller plus loin

- Kakushadze & Serur, *151 Trading Strategies*, §2.2 à §2.57 (formules de payoff, points morts, gains/pertes max de chaque stratégie).
- Hull, ch. 12 (stratégies d'échanges impliquant des options).
- Bouzoubaa & Osseiran, ch. 6 (couvertures traditionnelles, spreads verticaux, autres spreads, combinaisons).
