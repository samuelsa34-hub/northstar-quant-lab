# Module 10 — Delta-hedging, gamma trading et P&L d'un trader d'options

> **Objectif** : savoir couvrir une option jour par jour, comprendre **d'où vient le P&L** d'une position couverte (gamma contre theta, vol réalisée contre vol implicite), choisir **quand** re-couvrir et quoi faire quand le marché bouge.
> **Code** : `optionslab/hedging.py`, `examples/delta_hedge_walkthrough.py` · **Figures** : `09_delta_hedge_pnl.png`, `10_erreur_couverture.png`, `16_cas_hedge_trajectoire.png`

---

## 1. Intuition

Un teneur de marché vend une option à un client. Il ne veut pas parier sur la direction : il **neutralise son delta** en achetant (ou vendant) $\Delta$ actions. Mais le delta change quand le spot bouge (gamma) : il doit **ré-ajuster** sans cesse. Ce processus a un coût ou un gain. **Le prix de l'option, c'est l'espérance du coût de cette couverture.** Et le P&L du trader, c'est la différence entre ce qu'il a encaissé et ce que la couverture lui a réellement coûté.

## 2. La mécanique pour un vendeur de call

```
Spot monte  -> delta du call monte -> le vendeur doit ACHETER des actions (plus cher)
Spot baisse -> delta du call baisse -> le vendeur doit VENDRE des actions (moins cher)
=> Un vendeur d'options (short gamma) achète haut et vend bas : il perd à chaque aller-retour.
   Sa compensation : le theta (la prime qui fond chaque jour en sa faveur).

Pour un ACHETEUR d'options (long gamma), c'est l'inverse :
Spot monte -> il vend des actions (haut) ; spot baisse -> il en rachète (bas).
=> Il "scalpe" les mouvements : c'est le GAMMA SCALPING. Il paie le theta en échange.
```

## 3. La formule du P&L (la plus importante du cours)

Sur un intervalle $dt$, pour une option achetée et couverte en delta à la vol implicite $\sigma_i$ :

$$\boxed{d\text{P\&L} \approx \frac{1}{2}\Gamma S^2\left[\left(\frac{dS}{S}\right)^2 - \sigma_i^2\,dt\right] = \frac{1}{2}\Gamma S^2\left(\sigma_r^2 - \sigma_i^2\right)dt}$$

| Terme | Signification | Unité |
|---|---|---|
| $\Gamma$ | Gamma de la position | 1/€ |
| $S$ | Spot | € |
| $(dS/S)^2$ | Rendement réalisé au carré sur la période (≈ $\sigma_r^2 dt$) | sans unité |
| $\sigma_i^2 dt$ | Variance « pricée » sur la période (c'est le theta, en unités de gamma) | sans unité |
| $\sigma_r$ | Vol réalisée | /√an |

**Démonstration en une ligne** : Taylor $dV = \Delta dS + \frac{1}{2}\Gamma dS^2 + \Theta dt$ ; on est couvert donc le terme $\Delta dS$ s'annule ; et par l'EDP de BS (r = 0), $\Theta = -\frac{1}{2}\sigma_i^2 S^2\Gamma$.

**Conséquences** :
1. Un acheteur d'option couvert **gagne si la vol réalisée > vol implicite**, perd sinon. Le vendeur, l'inverse.
2. Le P&L est **pondéré par le gamma** au moment du mouvement : un gros mouvement quand l'option est ATM et proche de l'échéance (gamma élevé) compte bien plus qu'un mouvement loin du strike. **Le P&L dépend du chemin** (*path dependency*).
3. Le **point mort quotidien** : le mouvement qui équilibre gamma et theta est $\sigma_i\sqrt{dt}$. Vol 20 % → **1,26 %** par jour (252 j) ou **1,05 %** (365 j calendaires). Si le titre bouge plus que ça en moyenne, le long gamma gagne.

### Exemple chiffré

Call ATM 1 mois, vol 20 %, $r = 0$ : gamma 0,0696, theta −0,0381 €/jour.
- Move de 1 % (1 €) : gain gamma = ½ × 0,0696 × 1² = **0,035 €** < theta 0,038 → perte nette de 0,003 €.
- Move de 2 % : gain gamma = ½ × 0,0696 × 4 = **0,139 €** > 0,038 → gain net de 0,10 €.

## 4. Simulation : la vol réalisée décide

![P&L du delta hedge](../figures/09_delta_hedge_pnl.png)

Call ATM 3 mois acheté à 20 % de vol, couvert 63 fois (quotidiennement), 2 000 scénarios :

| Vol réalisée | P&L moyen | Écart-type | Lecture |
|---|---|---|---|
| 15 % | **−1,00** | 0,45 | On a payé trop cher la vol |
| 20 % | **+0,00** | 0,44 | Prix juste : P&L nul en moyenne, mais **pas nul trajectoire par trajectoire** |
| 25 % | **+1,01** | 0,70 | On a acheté la vol bon marché |

Vérification : vega du call ATM 3 mois = 0,199 par point ; 5 points d'écart × 0,199 ≈ **1,00** ✓. **Le P&L d'une option couverte ≈ vega × (vol réalisée − vol implicite).**

## 5. Couverture discrète : l'erreur qu'on ne peut pas éliminer

![Erreur de couverture](../figures/10_erreur_couverture.png)

Même quand vol réalisée = vol implicite, le P&L n'est pas nul : on ne couvre pas en continu. L'écart-type de l'erreur décroît en $1/\sqrt{n}$ (nombre de re-couvertures). Passer de 63 à 252 re-couvertures ne divise l'erreur que par 2, tout en multipliant les **coûts de transaction** par 4.

$$\text{Écart-type de l'erreur} \approx \sqrt{\frac{\pi}{4}}\,\frac{\mathcal{V}\,\sigma}{\sqrt{n}}\quad\text{(Derman-Kamal / Bertsimas-Kogan-Lo)}$$

avec $\mathcal{V}$ le vega **brut** (par unité de vol, soit 100 × le vega par point). Vérification : call ATM 3 mois, $\mathcal{V} = 19{,}92$, $\sigma = 0{,}2$, $n = 63$ → $0{,}886 \times 19{,}92 \times 0{,}2 / 7{,}94 =$ **0,445**, contre **0,441** en simulation ✓.

## 6. Quand re-couvrir ? (le « detailing » de la couverture)

| Méthode | Règle | + | − |
|---|---|---|---|
| **Temps fixe** | Tous les jours à la clôture (ou toutes les heures) | Simple, auditable | Ignore la taille des mouvements |
| **Bande de delta** | Re-couvrir quand le delta du book sort de ±X actions (ex. ±5 % du delta max) | S'adapte à l'activité | Réagit au bruit intraday |
| **Bande de prix** | Re-couvrir à chaque mouvement de ±k % du spot | Lié au gamma | |
| **Whalley-Wilmott** | Bande optimale $\propto (\text{coût} \times \Gamma^2 S)^{1/3}$ | Optimise coût vs risque | Plus complexe |
| **Hedging à la vol réalisée attendue** | Calculer le delta avec la vol qu'on anticipe, pas l'implicite | P&L plus lisse si la prévision est bonne | Risque de modèle |

**Règles de desk** :
1. Plus on est **short gamma**, plus on doit couvrir souvent (le risque de « gap » est contre nous).
2. Un **long gamma** peut se permettre de laisser courir (laisser le delta s'accumuler dans le sens du mouvement = garder de la convexité), au risque d'un retour.
3. Toujours re-couvrir avant le week-end et avant les événements (BCE, Fed, résultats).
4. Delta à utiliser : **delta ajusté du skew** en equity (module 07).

## 7. Étude détaillée : 30 jours de couverture d'un call vendu

Un market maker **vend 10 calls** (1 000 options) ATM 1 mois à 20 % de vol sur une action à 100 €. Il encaisse 1 000 × 2,287 = **2 287 €** et achète 511 actions. Taux nul pour simplifier. Vol réalisée sur la trajectoire ≈ 20 %. Extrait de `examples/delta_hedge_walkthrough.py` :

![Trajectoire](../figures/16_cas_hedge_trajectoire.png)

| Jour | Spot | Delta | Gamma position | Theta encaissé/jour | Trade (actions) | Détenues | P&L cumulé |
|---|---|---|---|---|---|---|---|
| 0 | 100,00 | 0,511 | −69,6 | +38,1 | **+511** | 511 | 0 |
| 2 | 101,46 | 0,614 | −68,1 | +38,4 | +100 | 614 | +5 |
| 3 | 102,76 | 0,701 | −62,1 | +35,9 | +88 | 701 | −15 |
| 10 | 100,68 | 0,566 | −83,5 | +46,4 | **−149** | 566 | +66 |
| 11 | 102,34 | 0,702 | −74,3 | +42,6 | **+135** | 702 | −3 |
| 20 | 104,11 | 0,891 | −54,2 | +32,2 | +57 | 891 | +276 |
| 22 | 101,53 | 0,701 | −115,5 | +65,2 | −142 | 701 | +240 |
| 25 | 99,21 | 0,371 | **−162,7** | +87,8 | **−316** | 371 | +118 |
| 28 | 96,65 | 0,011 | −20,1 | +10,3 | −109 | 11 | +133 |
| 30 | 95,18 | 0,000 | 0 | 0 | 0 | 0 | **+122** |

**Ce qu'il faut lire** :
- **Jours 10-11** : le spot fait 102,65 → 100,68 → 102,34. Le trader vend 149 actions à 100,68 puis en rachète 135 à 102,34 : **il vend bas et rachète haut**. Ces allers-retours coûtent : le P&L passe de +164 (J9) à −3 (J11). C'est le coût du **short gamma**.
- **Jours 12-21** : le spot dérive lentement à la hausse sans à-coups : le theta encaissé (≈ 40 €/jour) dépasse les pertes de gamma → le P&L remonte à +292.
- **Jour 25** : à 5 jours de l'échéance, le spot repasse sous le strike : le gamma est maximal (−163, soit 2,3× celui de J0). Un mouvement de −2 % force la vente de 316 actions d'un coup. **C'est la zone dangereuse : gamma de fin de vie près du strike** (voir *pin risk*, module 11).
- **Échéance** : le call finit OTM, le trader n'a plus d'actions. P&L final +122 € sur une prime de 2 287 € : la vol réalisée a été légèrement inférieure à 20 %.

## 8. Gamma scalping (le point de vue de l'acheteur)

Stratégie : acheter un straddle ATM (long gamma, long vega, short theta) et couvrir le delta à seuils fixes.

1. Spot monte de 2 % → le straddle a pris du delta positif → **vendre** des actions (prise de profit en haut).
2. Spot revient → delta négatif → **racheter** les actions (en bas).
3. Chaque aller-retour « verrouille » ½ Γ dS². Il faut en faire assez pour payer le theta.

**Quand ça marche** : marché nerveux qui oscille (vol réalisée intraday élevée), avant un événement, quand la vol implicite est basse par rapport à la vol réalisée récente.
**Quand ça échoue** : marché qui s'endort ou qui trende lentement sans retour (on paie le theta et on re-couvre trop tôt).

## 9. Couverture du gamma et du vega

L'action a un gamma nul : pour réduire un gamma short, il faut **acheter des options**.

**Exemple** : book short gamma −5 000 (par 1 € de spot). Option de couverture : call ATM court terme avec gamma 0,0696 par option → acheter 5 000 / 0,0696 ≈ **71 840 options** (718 contrats). Ce faisant on ajoute du delta (0,51 × 71 840 ≈ 36 700 actions) et du vega : on **recalcule le delta** et on le neutralise avec l'action **en dernier**.

Pour neutraliser gamma ET vega, il faut **deux options** de maturités différentes (système de 2 équations à 2 inconnues), puis l'action pour le delta.

## 10. Coûts de transaction et vol de Leland

Avec un coût proportionnel $k$ (aller simple, en % du nominal) et des re-couvertures tous les $\delta t$, Leland (1985) montre que le vendeur doit pricer avec une vol **majorée** :

$$\sigma_{Leland}^2 = \sigma^2\left(1 + \sqrt{\frac{2}{\pi}}\frac{k}{\sigma\sqrt{\delta t}}\right)$$

C'est une des raisons pour lesquelles **le vendeur d'options demande une vol plus haute que la vol attendue** (spread bid/ask en vol).

## 11. En Python

```python
from optionslab.hedging import simulate_delta_hedge, hedge_pnl_distribution, gamma_theta_breakeven_move
print(gamma_theta_breakeven_move(0.20, days=1, year=252))   # 1.26 %
res = hedge_pnl_distribution(n_sims=2000, sigma_implied=0.20, sigma_realized=0.25, n_rebal=63)
print(res["mean"], res["std"])                              # ≈ +1.0, 0.7
one = simulate_delta_hedge(position=-1, tc_bps=5, seed=3)   # vendeur, 5 bp de frais
```

## 12. Questions d'entretien

1. **Tu as vendu un call et tu le couvres. Le marché monte de 3 % puis revient. As-tu gagné ou perdu ?** → Perdu (short gamma) : tu as acheté des actions dans la hausse et les as revendues dans la baisse. Compensé (ou non) par le theta encaissé.
2. **Écris le P&L d'une option couverte en delta.** → $\frac{1}{2}\Gamma S^2(\sigma_r^2 - \sigma_i^2)dt$.
3. **Vol implicite 32 %. Quel mouvement quotidien rend le gamma rentable ?** → 32 %/16 = 2 %.
4. **Pourquoi deux traders avec la même vol réalisée moyenne peuvent-ils avoir des P&L différents ?** → Le P&L est pondéré par le gamma au moment des mouvements (dépendance au chemin).
5. **Comment couvrir le gamma ?** → Avec des options ; puis re-neutraliser le delta avec le sous-jacent.
6. **Faut-il couvrir plus souvent quand on est long ou short gamma ?** → Short gamma : le risque d'un gros mouvement non couvert joue contre toi.
7. **Si tu couvres 4 fois plus souvent, l'erreur de couverture est divisée par ?** → 2 ($1/\sqrt n$).
8. **Pourquoi le delta d'un trader equity diffère-t-il du delta BS ?** → Skew / corrélation spot-vol : on utilise un delta ajusté (souvent plus faible pour un call).

## Pour aller plus loin

- Hull, ch. 19 (delta hedging, gamma, vega, couverture en pratique).
- Bouzoubaa & Osseiran, ch. 3.7 (le coût de la couverture) et ch. 5.
- Kakushadze & Serur, §7 (stratégies de volatilité : gamma trading, vol réalisée vs implicite).
