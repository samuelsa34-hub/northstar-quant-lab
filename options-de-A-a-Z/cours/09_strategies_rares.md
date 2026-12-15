# Module 09 — Stratégies rares, atypiques et « de desk »

> **Objectif** : connaître les structures qu'on voit peu dans les manuels mais qu'utilisent les traders expérimentés, comprendre **pourquoi** elles existent (souvent : supprimer un risque précis ou exploiter le skew), et savoir les monter long et short.
> **Code** : `optionslab/strategies.py` (dictionnaire `RARE`) · **Figure** : `figures/08_strategies_rares.png`

---

![Stratégies rares](../figures/08_strategies_rares.png)

**Convention** : $S_0 = 100$, $w = 5$, $T = 3$ mois, $r = 3\,\%$, vol 20 % (sauf mention). Les profils sont recalculables avec `CATALOG[nom](...).summary()`.

---

## 1. Les « lézards » : vendre de la vol sans risque d'un côté

### 1.1 Jade lizard (haussier, short vol)

**Construction** : short put OTM + short call spread OTM (short call $K_2$, long call $K_3$).

**Idée** : un short strangle dont la jambe call est **bornée** par un call acheté. La règle d'or : si le **crédit total ≥ largeur du call spread** ($K_3 - K_2$), alors **aucune perte possible à la hausse** — au pire, à la hausse, on perd la largeur du spread, déjà payée par le crédit.

**Exemple** (vol 22 %, strikes 96,5 / 107 / 109,8 dans la figure) : crédit 3,24 > largeur 2,8 → perte à la hausse impossible ; point mort unique à la baisse **93,26**.

| | Jade lizard (vendeur) | Reverse (acheteur) |
|---|---|---|
| Δ | + | − |
| Γ, V | −, − | +, + |
| Θ | + | − |
| Risque | Baisse forte (le put vendu) | La prime |

**Quand** : action qu'on veut bien détenir plus bas, vol implicite élevée, biais haussier, **skew prononcé** (le put vendu est cher).

### 1.2 Twisted sister (reverse jade lizard) — baissier

Short call OTM + short **put spread** OTM. Symétrique : si crédit ≥ largeur du put spread → **aucun risque à la baisse**, risque illimité à la hausse. Exemple : crédit 3,84, point mort **106,34**. Utile sur un titre surévalué en marché calme.

### 1.3 Big lizard

Short straddle ATM + call OTM acheté. Crédit 6,88, points morts 93,12 / 106,88, et risque **borné** à la hausse : perte max = (strike du call acheté − strike du straddle) − crédit = 10 − 6,88 = 3,12. Si le crédit dépasse cette distance, le risque à la hausse disparaît complètement. Plus de theta que le jade lizard, plus de risque à la baisse.

---

## 2. Papillons déformés

### 2.1 Broken-wing butterfly (skip-strike butterfly)

**Construction** : +1 C($K_1$), −2 C($K_2$), +1 C($K_4$) avec l'aile haute **sautée** (strikes 95/100/110).

**Idée** : en éloignant une aile, on rend le papillon **gratuit ou créditeur** : ici crédit 0,24 ⇒ **aucune perte si le marché baisse**, gain max 5,24 à 100, perte max 4,76 au-dessus de 110.

| Version | Vue |
|---|---|
| Call BWB (aile haute éloignée) | Neutre à légèrement baissier, aucun risque à la baisse |
| Put BWB (aile basse éloignée) | Neutre à légèrement haussier, aucun risque à la hausse |
| Short BWB | Pari sur une sortie de zone dans le sens de l'aile courte |

### 2.2 Christmas tree (sapin de Noël)

**Construction** (calls) : +1 C(95), −3 C(105), +2 C(110). Variante d'échelle : on vend plusieurs options au même strike pour **financer** les ailes.

**Profil** : coût 2,64, gain max 7,36 autour de 105, perte bornée des deux côtés (−2,64). Plus asymétrique qu'un papillon : c'est un pari **« hausse modérée jusqu'à 105 »**.

> Note de vocabulaire : certains manuels appellent « Christmas tree » le *ladder* (+1, −1, −1 sur trois strikes croissants, codé `bull_call_ladder`). Toujours préciser les quantités avec un client.

### 2.3 Batman (double ratio spread)

**Construction** : ratio put spread (+1 P(95), −2 P(90)) + ratio call spread (+1 C(105), −2 C(110)).

**Profil** : deux « oreilles » de gain à 90 et 110 (4,43 chacune), légère perte au centre (−0,57), perte **forte aux extrêmes**. Points morts 85,6 / 94,4 / 105,6 / 114,4. C'est un pari « **le marché va bouger, mais pas trop** » — l'inverse d'un butterfly au centre, avec des risques de queue des deux côtés.

---

## 3. ZEBRA — l'action « sans valeur temps »

**ZEBRA = Zero Extrinsic Back RAtio** : +2 calls ITM (typiquement delta 0,70), −1 call ATM.

**Idée** : la valeur temps des 2 calls ITM achetés ≈ la valeur temps du call ATM vendu. La position :
- se comporte comme **100 actions** (delta ≈ 1) à la hausse ;
- a une **perte limitée** à la baisse (on ne peut perdre que la prime, environ 2 × la valeur intrinsèque) ;
- a un theta quasi nul.

C'est une **alternative à l'achat d'actions** pour un capital réduit, avec un « stop-loss » intégré. Avec nos strikes (2 × C(90), −C(100)) : coût 18,21, delta 1,21, theta −0,009/j.

---

## 4. Structures à double maturité

### 4.1 Double diagonal

Short strangle court terme (P 95, C 105, 3 mois) + long strangle long terme plus large (P 90, C 110, 6 mois).

- **Long vega** (l'option longue a plus de vega), **long theta** (la courte décroît plus vite), **short gamma** court terme.
- Profil « tente » qui gagne si le spot reste dans la zone **et** si la vol ne s'effondre pas.
- Après l'échéance courte, on peut **revendre** de nouveaux strangles courts sur les mêmes options longues (*rolling*) : c'est une machine à theta financée.

### 4.2 Ratio calendar

−2 C(105, 3 mois) +1 C(105, 6 mois). Plus de theta qu'un calendar 1x1, mais **risque à la hausse non couvert** sur une option. Pari : « marché calme, puis hausse lente ».

### 4.3 Calendar sur événement (earnings calendar)

Vendre l'échéance qui **contient** la publication de résultats (vol gonflée) et acheter l'échéance suivante : après l'annonce, la vol courte s'effondre plus que la longue (*vol crush*). Voir étude de cas 3, module 11.

---

## 5. Arbitrages et structures de financement

| Structure | Construction | Payoff | Usage |
|---|---|---|---|
| **Conversion** | +action +P(K) −C(K) | $K$ certain | Arbitrer un call trop cher |
| **Reversal** | −action +C(K) −P(K) | $-K$ certain | Arbitrer un put trop cher |
| **Box** | bull call + bear put spreads | $K_2 - K_1$ certain | Prêt/emprunt implicite |
| **Jelly roll** | long calendar call + short calendar put (même K) | différence de deux forwards synthétiques | Arbitrage de **dividendes et de taux** entre deux échéances |
| **Covered call synthétique** | short put | = covered call | Sans capital, sans dividende |

**Jelly roll** (rare !) : (−C(K, T₁) + P(K, T₁)) + (C(K, T₂) − P(K, T₂)) = court forward synthétique en T₁ + long forward synthétique en T₂ → c'est un **forward-start forward** : sa valeur révèle le coût de portage (taux − dividendes) entre T₁ et T₂. Les desks l'utilisent pour trader le **dividende implicite** d'une période.

---

## 6. Structures « exotiques » montées avec des vanilles

### 6.1 Put spread collar / « fence » à trois jambes

Action + put spread acheté (95/85) + call vendu (110). Protection entre 95 et 85 seulement, financée par le plafond à 110. **Moins chère qu'un collar**, mais la protection s'arrête en cas de krach sous 85. C'est la structure de couverture la plus vendue aux corporates.

### 6.2 Risk reversal delta-hedgé (trade de skew)

Long C(110) / short P(90) + vente de $\Delta$ actions. Plus de risque directionnel : on est **long vanna** et on parie sur l'**aplatissement** du skew (la vol des puts baisse relativement à celle des calls).

### 6.3 Strangle « 25-delta » contre straddle (trade de kurtosis / butterfly de vol)

Long strangle 25Δ, short straddle ATM, **vega-neutre** (ajuster les quantités). On est **long volga** : on gagne si les ailes du smile se renchérissent relativement à l'ATM (marché qui anticipe des queues épaisses).

### 6.4 Gamma scalping d'un straddle

Acheter un straddle ATM et le **delta-hedger** à intervalles fixes ou à seuils de delta. Ce n'est plus une stratégie de direction : c'est **acheter de la vol implicite pour récolter de la vol réalisée** (module 10).

### 6.5 Dispersion (rare hors hedge funds)

Vendre de la vol sur l'indice (straddle Euro Stoxx 50) et acheter de la vol sur ses composants (straddles sur les actions). On est **short corrélation** : on gagne si les actions bougent beaucoup individuellement mais se compensent dans l'indice. Module 14.

### 6.6 Variance « courte » via le skew : put 1x2 + call

Les desks de vol vendent la « queue » via des structures 1x2 sur l'indice et achètent un call pour garder du gamma à la hausse. Risque principal : krach (voir matrice de scénarios module 16).

---

## 7. Tableau de synthèse

| Stratégie | Coût | Δ | Γ | Vega | Risque principal | Quand |
|---|---|---|---|---|---|---|
| Jade lizard | crédit | + | − | − | Krach | Haussier, vol haute, skew fort |
| Twisted sister | crédit | − | − | − | Squeeze haussier | Baissier, vol haute |
| Big lizard | crédit | + | − − | − − | Baisse | Range, vol très haute |
| Broken-wing butterfly | ≈ 0 / crédit | − (call) | − | − | Au-delà de l'aile éloignée | Niveau cible + direction |
| Christmas tree | débit | ≈ 0 | − | − | Faible | Hausse modérée vers un niveau |
| Batman | ≈ 0 | ≈ 0 | − | − | Queues | Mouvement modéré |
| ZEBRA | débit | ≈ +1 | ≈ 0 | ≈ 0 | La prime | Remplacer l'action |
| Double diagonal | débit | ≈ 0 | − | + | Gros move court terme | Range + vol longue qui monte |
| Jelly roll | ≈ 0 | 0 | 0 | 0 | Dividende, taux | Arbitrage de portage |
| Dispersion | variable | 0 | + (single) / − (index) | | Hausse de corrélation (krach) | Corrélation implicite trop haute |

## 8. En Python

```python
from optionslab.strategies import RARE, CATALOG
for name in RARE:
    print(CATALOG[name](S0=100, w=0.05, T=0.25, r=0.03, sigma=0.20).summary())
```

## 9. Questions d'entretien

1. **Qu'est-ce qu'un jade lizard et quelle est sa condition clé ?** → Short put + short call spread ; crédit ≥ largeur du call spread ⇒ pas de risque à la hausse.
2. **Comment rendre un butterfly gratuit ?** → Broken-wing : éloigner une aile, au prix d'un risque dans cette direction.
3. **À quoi sert un jelly roll ?** → Arbitrer le coût de portage (dividendes, taux) entre deux échéances.
4. **Comment parier sur la pente du skew sans risque directionnel ?** → Risk reversal delta-hedgé.
5. **Pourquoi un ZEBRA plutôt que l'action ?** → Delta ≈ 1, capital réduit, perte bornée, quasi pas de valeur temps.

## Pour aller plus loin

- Kakushadze & Serur, §2.14-2.17 (ladders), §2.40.1 et §2.41.1 (papillons modifiés), §2.54-2.57 (seagulls) ; §6-7 pour la dispersion et la volatilité comme actif.
- Bouzoubaa & Osseiran, ch. 6.3 (autres spreads), ch. 8 (dispersion).
