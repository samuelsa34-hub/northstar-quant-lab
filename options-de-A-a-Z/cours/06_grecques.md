# Module 06 — Les grecques : le tableau de bord du trader

> **Objectif** : pour chaque grecque, savoir ce qu'elle mesure, sa formule, son unité, son ordre de grandeur, comment elle évolue avec le spot et le temps, et **ce qu'on en fait sur un desk**.
> **Code** : `optionslab/greeks.py` · **Figure** : `figures/03_grecques.png`

---

## 1. Intuition

Le prix d'une option dépend de 5 variables de marché : $S$, $\sigma$, $t$, $r$, $q$. Une **grecque** est la sensibilité du prix à l'une d'elles. Le développement de Taylor donne le P&L d'une variation simultanée :

$$\boxed{dV \approx \Delta\,dS + \tfrac{1}{2}\Gamma\,dS^2 + \mathcal{V}\,d\sigma + \Theta\,dt + \rho\,dr + \text{Vanna}\,dS\,d\sigma + \tfrac{1}{2}\text{Volga}\,d\sigma^2}$$

C'est la base du **P&L explain** quotidien (module 16).

**Option de référence de ce module** : call $S = K = 100$, $T = 1$, $r = 3\,\%$, $q = 0$, $\sigma = 20\,\%$, prix 9,4134.

![Grecques](../figures/03_grecques.png)

## 2. Tableau de synthèse

| Grecque | Définition | Formule (call, BSM) | Unité desk | Valeur réf. |
|---|---|---|---|---|
| Delta $\Delta$ | $\partial V/\partial S$ | $e^{-qT}N(d_1)$ | actions / option | **0,5987** |
| Gamma $\Gamma$ | $\partial^2 V/\partial S^2$ | $\dfrac{e^{-qT}n(d_1)}{S\sigma\sqrt{T}}$ | delta par € de spot | **0,01933** |
| Vega $\mathcal{V}$ | $\partial V/\partial\sigma$ | $S e^{-qT}n(d_1)\sqrt{T}$ | € par **point** de vol | **0,3867** |
| Theta $\Theta$ | $\partial V/\partial t$ | voir §6 | € par **jour** | **−0,01474** |
| Rho $\rho$ | $\partial V/\partial r$ | $KTe^{-rT}N(d_2)$ | € par **1 %** de taux | **0,5046** |
| Vanna | $\partial^2 V/\partial S\partial\sigma$ | $-e^{-qT}n(d_1)\,d_2/\sigma$ | delta par point de vol | −0,00097 |
| Volga (vomma) | $\partial^2 V/\partial\sigma^2$ | $\mathcal{V}\,d_1 d_2/\sigma$ | vega par point de vol | 0,00024 |
| Charm | $\partial\Delta/\partial t$ | voir code | delta par jour | −0,00013 |

$n(x) = e^{-x^2/2}/\sqrt{2\pi}$ est la densité normale. Le put a le **même gamma, vega, vanna, volga** que le call de même strike (parité linéaire en $S$) ; son delta vaut $\Delta_{call} - e^{-qT}$ (ici **−0,4013**).

## 3. Delta — la direction

**Intuition** : combien gagne l'option si le spot monte de 1 €. Aussi : nombre d'actions pour couvrir une option, et (grossièrement) probabilité de finir ITM.

| Option | Delta |
|---|---|
| Call très ITM | → 1 (se comporte comme l'action) |
| Call ATM | ≈ 0,5 (un peu plus à cause du drift et de la convexité) |
| Call très OTM | → 0 |
| Put | entre −1 et 0 |

**Exemple** : spot 100 → 101 : le call gagne ≈ 0,60 €. Position de 100 contrats (quotité 100) : delta position = 0,5987 × 10 000 = **5 987 actions**, **cash delta** = 598 700 €.

**Desk** : on raisonne en **cash delta** (delta × spot × quantité) pour additionner des sous-jacents différents. On couvre le delta avec l'action ou le future. Conventions FX : « 25-delta put » = put dont le delta vaut −0,25 → c'est ainsi qu'on désigne les strikes en change.

## 4. Gamma — la convexité

**Intuition** : de combien le delta change quand le spot bouge de 1 €. C'est l'accélération. Gamma > 0 (option achetée) : le delta **monte quand le spot monte** et **baisse quand il baisse** — on devient automatiquement plus long dans la hausse et plus court dans la baisse.

**Exemple** : spot 100 → 102 : delta ≈ 0,5987 + 0,01933 × 2 = 0,6374 (exact : 0,6365).

**Comportement** :
- maximal **près du strike** ;
- **explose à l'approche de l'échéance** pour une option ATM ($\Gamma \propto 1/\sqrt{T}$) : call ATM 1 semaine : gamma **0,144**, soit 7,4× celui du 1 an ;
- tend vers 0 loin de la monnaie.

**Gamma cash** (pour comparer des sous-jacents) : P&L de gamma pour un move de 1 % $= \frac{1}{2}\Gamma (0{,}01 S)^2$. Ici 0,0097 € par option.

**Desk** : être **long gamma** = gagner sur les gros mouvements (dans les deux sens) en re-couvrant (*gamma scalping*). Être **short gamma** = encaisser du theta mais perdre sur les gros mouvements et devoir « courir après le marché » (acheter haut, vendre bas). Module 10.

## 5. Vega — la volatilité

**Intuition** : combien gagne l'option si la vol implicite monte de 1 point (20 % → 21 %).

**Exemple** : +1 point de vol → +0,3867 €. Pour 100 contrats : **+3 867 €** par point.

**Comportement** :
- maximal ATM (en prix) ;
- **croît comme $\sqrt{T}$** : les options longues sont des instruments de vol, les courtes des instruments de gamma. Call ATM 1 semaine : vega 0,055 seulement.
- **Gamma et vega sont liés** : $\mathcal{V} = \Gamma\,\sigma S^2 T$. Même « forme » en spot, mais le gamma se concentre sur le court terme, le vega sur le long terme.

**Desk** : le vega se gère **par maturité** (« bucketé ») car les vols 1 mois et 2 ans ne bougent pas pareil. Une position long gamma 1 mois / short vega 1 an (calendaire) est classique.

## 6. Theta — le temps

**Formule (call)** :
$$\Theta = -\frac{S e^{-qT}n(d_1)\sigma}{2\sqrt{T}} - rKe^{-rT}N(d_2) + qSe^{-qT}N(d_1)$$

**Intuition** : ce que coûte (ou rapporte) une journée qui passe, toutes choses égales par ailleurs. Le premier terme, de loin le plus gros, est le **coût de la convexité**.

**Exemple** : call réf. : −0,0147 €/jour ; call ATM 1 semaine : −0,083 €/jour (le theta s'accélère à l'approche de l'échéance, en $1/\sqrt{T}$).

**Relation fondamentale** (EDP de BS avec $r = q = 0$) :
$$\Theta = -\tfrac{1}{2}\sigma^2 S^2 \Gamma$$
**Le theta est le loyer du gamma.** Une option ne « perd » pas de valeur par magie : elle paie chaque jour l'assurance contre les mouvements. Si le spot bouge plus que ce que la vol implicite prévoit, le gamma rapporte plus que le theta ne coûte.

**Desk** : theta en € par jour **calendaire** ou **ouvré** selon les maisons ; attention aux week-ends (on encaisse 3 jours de theta le vendredi soir sur certains systèmes, d'où le « weekend effect » dans la vol implicite courte).

## 7. Rho — les taux

**Intuition** : un call est un achat à terme (on paie $K$ plus tard) → taux plus hauts = strike actualisé plus faible = call plus cher. Put : inverse.

**Exemple** : +1 % de taux → call +0,50 €, put −0,47 €. Négligeable sur du court terme equity, **essentiel** sur les longues maturités, les options de taux et le change (on parle alors de **rho domestique** et **rho étranger**).

## 8. Grecques de second ordre (celles qui font la différence en entretien)

### Vanna = $\partial\Delta/\partial\sigma = \partial\mathcal{V}/\partial S$
- Comment le delta bouge quand la vol bouge.
- Positive pour un call OTM (vol ↑ → plus de chances de finir ITM → delta ↑), négative pour un call ITM. Call 110 : vanna **+0,0083**.
- **Clé en equity** où spot et vol sont **négativement corrélés** : quand le marché baisse, la vol monte, et le delta d'un book bouge deux fois. Le **risk reversal** (long call OTM / short put OTM) est l'instrument de vanna par excellence.

### Volga (vomma) = $\partial\mathcal{V}/\partial\sigma$
- La convexité en vol. Positive pour les options OTM (call 110 : **0,00188** contre 0,00024 ATM).
- Explique pourquoi les **ailes du smile** sont plus chères : le vendeur d'options OTM est short volga et demande une prime. Le **butterfly** de vol est l'instrument de volga.

### Charm = $\partial\Delta/\partial t$
- La « dérive » du delta quand le temps passe, à spot constant. Un call OTM perd du delta chaque jour, un call ITM en gagne.
- Pourquoi c'est important : le **lundi matin**, un book non touché depuis vendredi a un delta différent sans que le marché ait bougé.

### Speed = $\partial\Gamma/\partial S$, Color = $\partial\Gamma/\partial t$
- Comment le gamma lui-même bouge. Utiles pour les books très concentrés près de l'échéance.

## 9. Mettre tout ensemble : P&L d'une journée

Call réf. ; le lendemain : spot 102, vol 21 %.

| Contribution | Calcul | € |
|---|---|---|
| Delta | 0,5987 × 2 | +1,197 |
| Gamma | ½ × 0,01933 × 2² | +0,039 |
| Vega | 0,3867 × 1 | +0,387 |
| Theta | −0,0147 × 1 | −0,015 |
| Vanna | −0,00097 × 2 × 1 | −0,002 |
| **Total expliqué** | | **+1,606** |
| Full revaluation (BS recalculé) | | **+1,603** |

L'« inexpliqué » de 0,003 vient des ordres supérieurs. **Sur un desk, un inexpliqué important signale une grecque manquante, un mauvais marquage ou une erreur de booking.**

## 10. Les grecques d'une stratégie

Les grecques sont **additives** : grecque d'un portefeuille = somme des quantités × grecques. Exemples (3 mois, vol 20 %, voir module 08) :

| Stratégie | Delta | Gamma | Vega | Theta | Lecture |
|---|---|---|---|---|---|
| Long straddle | ≈ 0 | **+** | **+** | **−** | Pari pur sur l'amplitude |
| Short strangle | ≈ 0 | **−** | **−** | **+** | Vente d'assurance |
| Risk reversal long | **+** | ≈ 0 | ≈ 0 | ≈ 0 | Delta + vanna, joue le skew |
| Calendar spread | ≈ 0 | **−** | **+** | **+** | Short gamma court, long vega long |
| Butterfly long | ≈ 0 | **−** au centre | **−** | **+** | Pari sur un niveau précis |

## 11. Comment on couvre chaque grecque

| Risque | Instrument de couverture | Remarque |
|---|---|---|
| Delta | Action, future, forward | Linéaire : ne touche à rien d'autre |
| Gamma | **Une autre option** (court terme ATM) | L'action a gamma = 0 ! |
| Vega | Une autre option (même maturité) ou var swap | Bucketer par maturité |
| Theta | Ne se couvre pas : c'est le prix du gamma | |
| Rho | Futures de taux, swaps | |
| Vanna / volga | Risk reversals / butterflies | Pratique FX (méthode vanna-volga) |

**Ordre** : on neutralise d'abord gamma et vega **avec des options** (ce qui modifie le delta), **puis** le delta avec le sous-jacent.

## 12. En Python

```python
from optionslab.greeks import greeks, numerical_greeks
from optionslab.black_scholes import bs_price
print(greeks(100, 100, 1, 0.03, 0.2))                     # analytique
pricer = lambda S, sigma, T, r: bs_price(S, 100, T, r, sigma)
print(numerical_greeks(pricer, 100, 0.2, 1, 0.03))         # bump & reprice
```

## 13. Questions d'entretien

1. **Delta d'un call ATM ? Pourquoi pas exactement 0,5 ?** → $N(d_1)$ avec $d_1 = (r + \sigma^2/2)T/(\sigma\sqrt T) > 0$ : légèrement au-dessus de 0,5 (0,5987 ici).
2. **Pourquoi gamma est-il identique pour un call et un put de même strike ?** → $C - P$ est linéaire en $S$ (parité), donc dérivée seconde nulle.
3. **Tu es long gamma et le marché ne bouge pas. Que se passe-t-il ?** → Tu perds le theta chaque jour sans compensation.
4. **Quelle option a le plus de gamma : ATM 1 semaine ou ATM 1 an ?** → 1 semaine (∝ $1/\sqrt T$). Et le plus de vega ? 1 an (∝ $\sqrt T$).
5. **Peut-on couvrir le gamma avec l'action ?** → Non, l'action a un gamma nul. Il faut une option.
6. **Une option a vega 0,39 et le marché passe de 20 à 18 de vol. P&L ?** → −0,78 € par option.
7. **Qu'est-ce que la vanna et pourquoi intéresse-t-elle un trader equity ?** → $\partial\Delta/\partial\sigma$ ; en equity la vol monte quand le spot baisse, donc le delta d'un book se déforme plus que ne le prévoit le gamma seul.
8. **Démontre que $\Theta = -\frac{1}{2}\sigma^2S^2\Gamma$ quand $r = q = 0$.** → C'est l'EDP de BS avec $r = q = 0$.

## Pour aller plus loin

- Hull, ch. 19 (les lettres grecques).
- Bouzoubaa & Osseiran, ch. 5 (delta, gamma, vega, theta, rho, relations, volga et vanna, sensibilités multi-actifs).
