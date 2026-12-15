# Module 11 — Études de cas : mises en situation de trader

> **Objectif** : vivre des situations réelles de desk. Pour chacune : **le contexte → ce qui se passe sur l'option (prix, grecques) → les options du trader → la décision recommandée et pourquoi**.
> Tous les chiffres sont recalculables avec `examples/numeric_examples.py` et `examples/delta_hedge_walkthrough.py`. Hypothèses par défaut : $r = 3\,\%$, pas de dividende.

---

## Cas 1 — Le spot arrive sur le strike à l'échéance : le *pin risk*

### Contexte
Tu es market maker. Tu es **short 100 calls** (10 000 options, quotité 100) strike 100, échéance demain (J-1). Le spot est à 100. Tu es couvert en delta.

### Ce qui se passe sur l'option

![Pin risk](../figures/11_pin_risk.png)

| Spot | Delta J-1 | Delta 1 h avant | Gamma J-1 |
|---|---|---|---|
| 99,0 | 0,170 | 0,000 | 0,244 |
| 99,5 | 0,318 | 0,010 | 0,342 |
| **100,0** | **0,502** | **0,500** | **0,381** |
| 100,5 | 0,685 | 0,990 | 0,338 |
| 101,0 | 0,830 | 1,000 | 0,239 |

À une heure de l'échéance, le delta passe de **0 à 1 en 1 € de spot**. Ta couverture (5 000 actions à 100) doit devenir 0 ou 10 000 actions selon que le spot finit à 99,90 ou à 100,10. Gamma de la position à J-1 : 0,381 × 10 000 = **3 810 actions par euro**.

### Les risques
1. **Risque de couverture** : chaque oscillation autour de 100 t'oblige à acheter haut / vendre bas des milliers d'actions.
2. **Risque d'assignation** (*pin risk* au sens strict) : si le spot clôture à 100,02, tu ne sais pas combien de calls les détenteurs vont exercer (certains n'exercent pas à quelques centimes). Lundi, tu peux te retrouver avec 5 000 actions de trop ou de moins, **exposé au gap du week-end**.
3. **Effet d'aimant** : les gros open interest attirent le spot vers le strike à l'échéance (les teneurs de marché long gamma vendent les hausses et achètent les baisses autour du strike).

### Les options du trader
| Action | Coût | Effet |
|---|---|---|
| Ne rien faire | 0 | Risque maximal d'assignation incertaine |
| **Racheter les calls** la veille ou le matin | Spread bid/ask + valeur temps résiduelle | Supprime le risque. **Solution standard** |
| Rouler sur l'échéance suivante | Spread | Transfère le gamma vers une option à gamma plus faible |
| Acheter un call spread serré (99,5/100,5) | Faible | Plafonne le risque d'assignation |
| Couvrir avec le future plutôt que l'action | — | Ajustable après la clôture le lendemain |

**Décision recommandée** : réduire la position **avant** le dernier jour. Un short gamma de fin de vie près du strike est le pire risque par unité de prime. Règle de desk : « *never be short gamma at the pin* ».

---

## Cas 2 — Vendeur d'un call couvert jour par jour (30 jours)

Voir module 10, §7 : P&L final +122 € pour 2 287 € de prime encaissée. Points clés : les allers-retours J10-J11 coûtent 167 €, la fin de vie autour du strike (J22-J25) concentre le gamma. **Leçon** : le vendeur gagne sa vie dans les marchés qui « trendent » doucement et perd dans ceux qui oscillent violemment.

---

## Cas 3 — Résultats d'entreprise : le *vol crush*

### Contexte
Une action à 100 publie ses résultats demain soir. Le straddle ATM 7 jours cote **60 % de vol**. Hors événement, la vol « normale » du titre est 30 %.

### Calcul
- Straddle ATM 7 jours à 60 % : **6,63 €**. Le marché price un **mouvement d'environ ±6,6 %**.
- Vol implicite de la seule journée de l'annonce (module 07) : $\sqrt{(0{,}6^2 \times 7 - 0{,}3^2 \times 6)/1} = 140{,}7\,\%$ annualisée → **move pricé de 7,4 %** sur la journée.

Le lendemain, la vol retombe à 30 %. P&L de l'**acheteur** du straddle selon le mouvement :

| Move | Straddle après | P&L acheteur |
|---|---|---|
| 0 % | 3,07 | **−3,56** |
| ±3 % | 4,02 | −2,61 |
| ±5 % | 5,42 | −1,20 |
| +8 % | 8,12 | **+1,49** |
| −8 % | 7,99 | +1,37 |

### Analyse
Même avec un mouvement de 5 % (gros pour une action !), l'acheteur perd : la **vol crush** (60 % → 30 %) efface la moitié de la prime. Pour gagner, il faut que le move réalisé dépasse le move implicite (~7 %).

### Stratégies possibles
| Vue | Stratégie |
|---|---|
| Le marché sous-estime le move | Long straddle / strangle (ou long butterfly inversé) |
| Le marché surestime le move | **Short straddle couvert par des ailes (iron butterfly)** : on vend la vol gonflée avec un risque borné |
| Pas d'avis sur le move, mais la vol courte est trop chère vs la longue | **Calendar** : vendre l'échéance de l'événement, acheter la suivante |

**Décision type d'un desk** : comparer le move implicite à l'historique des moves post-résultats du titre (les 8 derniers trimestres). Si l'implicite est systématiquement au-dessus, vendre l'iron butterfly.

---

## Cas 4 — Krach : le put spread 1x2 vendu qui explose

### Contexte
Un book est **long 10 puts 100 / short 20 puts 90** (3 mois, quotité 100), monté « presque gratuitement ». Grecques : delta −100 actions, gamma −2, vega **−60 € par point**, theta +15 €/jour. Tout semble tranquille.

### Le choc
| Scénario | P&L |
|---|---|
| Spot −15 %, vol +15 points | **−4 092 €** |
| Spot −30 %, vol +25 points | **−13 657 €** |

![Matrice](../figures/15_matrice_scenarios.png)

### Pourquoi
- Les grecques locales (calculées à 100) ne voient pas le **changement de signe du delta** : sous 90, les 20 puts vendus dominent → le book devient **massivement long delta** dans la baisse.
- **Vega négatif** au pire moment : en krach, la vol explose (+15 à +40 points).
- **Skew** : la vol des puts 90 monte encore plus que l'ATM.

### Ce que fait le trader
1. **Avant** : regarder la **matrice de scénarios** (spot × vol), pas seulement les grecques. Fixer une limite de perte au scénario « −20 %, +20 vol ».
2. **Pendant** : racheter une partie des puts 90 (cher, mais le risque est non borné), ou acheter des puts 80 pour transformer le 1x2 en **put « condor »** (risque borné).
3. **Couvrir le delta** qui grossit à mesure que le spot baisse (vendre des futures).

**Leçon** : une stratégie à crédit qui « ne peut pas perdre » dans 95 % des cas finance souvent un risque de queue. **Toujours connaître sa perte au scénario extrême.**

---

## Cas 5 — Le short strangle testé : le spot monte vers le call vendu

### Contexte
Tu as vendu le strangle 95/105 3 mois pour **3,98 €** (vol 20 %). Un mois plus tard, le spot est à **105** et la vol à 22 %.

### État de la position
- Valeur du strangle : 4,55 € → P&L **−0,58 €**.
- Delta de la position : **−0,43** (tu es short 43 actions par strangle) — un strangle « delta neutre » est devenu un pari baissier.
- Gamma négatif : chaque euro de hausse supplémentaire aggrave la perte.

### Les choix
| Action | Mécanique | Avantage | Inconvénient |
|---|---|---|---|
| **Couvrir le delta** (acheter 0,43 action) | Garder le strangle, neutraliser la direction | Garde le theta | Si le spot redescend, la couverture perd |
| **Rouler le call** vers le haut | Racheter le call 105 (4,02), revendre le 112 (1,48) | Recentre la position | Décaisse 2,54 → augmente le risque global |
| **Rouler dans le temps** (up and out) | Racheter le 105, vendre le 115 à 5 mois (2,82) | Récupère plus de prime | Allonge la durée du risque |
| **Transformer en iron condor** | Acheter le call 112 | Borne le risque à la hausse | Coûte 1,48 |
| **Couper** | Racheter tout | Perte limitée à 0,58 | Matérialise la perte |

**Décision recommandée** : règle pré-définie. Les praticiens coupent ou ajustent quand la perte atteint **1× à 2× le crédit initial**, ou quand le delta dépasse ±0,30. Ici, la perte (15 % du crédit) est faible mais le **delta** est trop grand → **couvrir le delta** ou **rouler le call**. Ne jamais « moyenner à la baisse » en vendant plus de calls.

---

## Cas 6 — Covered call : l'action dépasse le strike

### Contexte
Tu détiens 100 actions à 100 €, tu as vendu le call 105 à 1 mois pour **0,71 €**. Une semaine avant l'échéance, l'action est à **110**.

### Situation
- Le call 105 vaut **5,11** (presque tout en valeur intrinsèque, 5,00). Ton gain est plafonné à 105 + 0,71.
- Si tu ne fais rien : tes actions seront appelées à 105.

### Choix
| Action | Résultat |
|---|---|
| Laisser assigner | Gain total = 5 + 0,71 = 5,71 € par action, fin de l'histoire |
| **Roll up and out** : racheter le 105 (5,11), vendre le 115 un mois plus loin (1,11) | Décaisse 4,00 : tu « rachètes » 10 € de hausse potentielle |
| Roll out même strike/plus long : vendre le 110 à 2 mois (4,06) | Quasi neutre en cash, garde l'action, nouveau plafond 110 |

**Piège** : sur une option **américaine**, un call ITM juste avant un **dividende** sera probablement exercé la veille du détachement (le détenteur veut le dividende). Si la valeur temps du call < dividende, attends-toi à être assigné.

---

## Cas 7 — Long call gagnant : que faire du profit ?

### Contexte
Tu as acheté le call 100 à 3 mois pour **4,36 €**. Un mois plus tard, l'action est à **112** : le call vaut **12,78** (+193 %). Delta 0,93 : ta position ressemble maintenant à **l'action** elle-même, avec la même exposition au retour.

### Choix
| Action | Effet |
|---|---|
| Vendre et encaisser | +8,42 € |
| **Transformer en call spread** : vendre le call 115 à 2 mois (2,60) | Encaisse 2,60, verrouille une partie de la hausse, réduit le theta et le vega ; gain max plafonné |
| **Roll up** : vendre le call 100, acheter le 112 | Récupère l'essentiel du gain, garde une exposition à la hausse pour un coût limité |
| Acheter un put 110 | Protège le gain (on obtient un « synthétique » de collar) |

**Principe** : une option très ITM a perdu son effet de levier et sa convexité ; elle immobilise du capital. Les traders **rechargent la convexité** en roulant vers un strike plus proche du spot.

---

## Cas 8 — Protective put après une baisse : monétiser l'assurance

### Contexte
Tu détiens l'action à 100 et tu as acheté le put 95 à 3 mois pour **1,67**. Un mois plus tard, l'action tombe à **85**, la vol passe à 28 %. Le put vaut **10,50** (delta −0,81).

### Choix
| Action | Effet |
|---|---|
| Garder | Protégé sous 95, mais tu ne profites pas d'un rebond avec le put |
| **Roll down** : vendre le put 95 (10,50), acheter le put 85 (3,66) | Encaisse **6,84** de cash, garde une protection ATM. Tu as « monétisé » l'assurance |
| Vendre le put et l'action | Sortie complète |

**Pourquoi c'est souvent optimal** : après le choc, la vol implicite est élevée → tu **revends cher** la vol du put ITM ; le nouveau put ATM a plus de gamma pour la suite.

---

## Cas 9 — Choc de vol sans mouvement du spot (vega pur)

Long straddle ATM 3 mois acheté à 20 % (7,97). Le lendemain, le spot n'a pas bougé mais la vol passe à **30 %** (tension géopolitique) : le straddle vaut **11,86** → **+3,89 €**, soit ≈ 10 points × vega 0,40 ✓.

**Décision** : le scénario rêvé de l'acheteur de vol. On peut **revendre une partie de la vega** (vendre une échéance plus longue = calendar) pour sécuriser, tout en gardant le gamma court terme.

---

## Cas 10 — Le gap de nuit sur un vendeur de straddle

Short straddle ATM 1 mois (4,60 €, vol 20 %), couvert en delta (delta ≈ 0). Annonce surprise : l'action ouvre à **−10 %**, la vol passe à 35 %. Le straddle vaut **11,22** → perte **−6,62 €**, soit 1,4× la prime encaissée. Le delta-hedge n'a servi à rien : **on ne couvre pas un gap**.

Approximation gamma : ½ × Γ × (10)² × 2 options = −6,9 € ✓ (le gamma « explique » presque tout).

**Leçon** : la couverture delta protège des petits mouvements, pas des sauts. Les vendeurs de vol se protègent avec des **ailes** (acheter des options OTM : iron butterfly) ou des **limites de gamma** avant les événements.

---

## Cas 11 — Le put down-and-in d'un autocall approche de la barrière

### Contexte
Une banque a vendu des autocalls à ses clients. Les clients sont **short d'un put down-and-in** (strike 100 %, barrière 60 %, 1 an restant, vol 25 %) : la banque est **long** de ce put et le couvre en **achetant** des actions (delta négatif).

### Ce qui se passe quand le marché baisse

| Spot | Prix DIP | Delta DIP | Delta put vanille |
|---|---|---|---|
| 90 | 4,04 | −0,37 | −0,57 |
| 80 | 9,57 | −0,78 | −0,74 |
| 70 | 20,37 | **−1,40** | −0,88 |
| 65 | 28,16 | **−1,71** | −0,93 |
| 61 | 35,36 | **−1,87** | −0,96 |
| ≤ 60 (activé) | = put vanille | **−0,96** | −0,96 |

- Près de la barrière, le delta du DIP **dépasse −1** : la banque doit détenir **1,87 action par put**, plus que le sous-jacent lui-même !
- Au moment où la barrière est touchée, le delta saute de −1,87 à −0,96 : la banque doit **vendre d'un coup ≈ 0,9 action par put**. Multiplié par des milliards de nominal d'autocalls, cela crée une **pression vendeuse à la barrière** (phénomène connu sur l'Euro Stoxx 50 et le Nikkei, et dans les crises de 2020).

### Ce que fait le desk
- **Lisser la barrière** dans le pricing et la couverture (*barrier shift* : couvrir comme si la barrière était à 58 % → delta moins violent).
- Limiter la concentration de barrières au même niveau.
- Acheter de la protection OTM (puts 55 %) pour réduire le gamma au voisinage de la barrière.

---

## Cas 12 — Le P&L explain du matin

### Contexte
Book : long 50 calls ATM 3 mois (quotité 100), short 2 800 actions. Grecques : delta −51, gamma +198, vega +990 €/pt, theta −129 €/j. Le lendemain : spot +3 %, vol +2 points.

| Contribution | € |
|---|---|
| Delta | −154 |
| Gamma | +891 |
| Vega | +1 979 |
| Theta | −129 |
| Vanna + volga | −15 |
| **Expliqué** | **+2 572** |
| Réel (full reval) | +2 463 |
| **Inexpliqué** | **−109** |

**Lecture** : le book a gagné grâce au **vega** (vol +2) et au **gamma** (move de 3 %, bien au-dessus du point mort de 1,26 %). L'inexpliqué (−4 %) vient des termes d'ordre 3 (speed : le gamma diminue quand le spot monte au-dessus du strike) et de la convention de theta. S'il dépassait 10 %, il faudrait chercher une erreur de marquage ou de booking.

---

## Synthèse : réflexes de trader

| Situation | Réflexe |
|---|---|
| Fin de vie près du strike | Réduire le gamma short **avant** le dernier jour |
| Événement binaire | Comparer move implicite vs historique ; vendre la vol avec des ailes |
| Stratégie à crédit « sans risque » | Matrice de scénarios, scénario extrême |
| Position vendue testée | Règle pré-définie (perte, delta), ajuster tôt |
| Option devenue très ITM | Recharger la convexité (roll) |
| Assurance qui a payé | Monétiser (roll down) |
| Choc de vol | Prendre une partie du vega, garder le gamma |
| Short gamma avant une annonce | Acheter des ailes / réduire |

## Pour aller plus loin

- Hull, ch. 19 (couverture en pratique), ch. 37 (mésaventures des marchés dérivés : leçons de gestion des risques).
- Bouzoubaa & Osseiran, ch. 10.3 (couverture des puts down-and-in), ch. 12 (autocalls).
