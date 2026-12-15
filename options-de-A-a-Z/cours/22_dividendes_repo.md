# Module 22 — Dividendes, repo et forwards : le risque caché des options sur actions

> **Objectif** : traiter les dividendes discrets, savoir quand exercer un call américain avant un détachement, extraire le dividende implicite des prix d'options et comprendre le risque de dividende des books (autocalls).
> **Code** : `optionslab/dividends.py` · **Labo** : exercice anticipé, dividende implicite, forward.

---

## 1. Intuition

Le jour du détachement, l'action perd environ le montant du dividende. Le détenteur d'un call ne touche pas ce dividende : son option perd de la valeur. Le détenteur d'un put en profite. Les dividendes futurs sont donc un **paramètre de prix** aussi important que la vol pour les maturités longues.

## 2. Le forward avec dividendes et coût d'emprunt

$$F = \left(S - PV(\text{div})\right)e^{(r - b)T}$$

| Terme | Sens |
|---|---|
| $PV(\text{div}) = \sum D_i e^{-rt_i}$ | Valeur actuelle des dividendes attendus avant $T$ |
| $b$ | Coût d'emprunt des titres (repo, *borrow fee*) : ce que coûte la vente à découvert |

Exemple : $S$ = 100, dividendes de 2 € dans 3 et 9 mois, $r$ = 3 %, emprunt 1 % → forward 1 an = **98,00**.

**Actions « hard-to-borrow »** : quand l'emprunt de titres est rare (beaucoup de vendeurs à découvert), $b$ peut atteindre plusieurs dizaines de %. Le forward chute, les puts deviennent chers et les calls bon marché : la parité semble « cassée », mais elle intègre en fait le coût d'emprunt.

## 3. Pricer avec des dividendes discrets (modèle « escrowed »)

On sépare le spot en une partie risquée $S^* = S - PV(\text{div})$ et les dividendes (certains), puis on applique Black-Scholes à $S^*$.

Exemple : call ATM 1 an, vol 20 % : **9,41** sans dividende, **7,21** avec deux dividendes de 2 € (chute de 23 %).

## 4. L'exercice anticipé d'un call américain

Rappel (module 02) : sans dividende, on n'exerce jamais un call américain avant l'échéance. Avec un dividende, exercer **juste avant** le détachement peut valoir le coup.

**Règle de Merton** : l'exercice juste avant un dividende $D$ n'est envisageable que si
$$D > K\left(1 - e^{-r\,\delta t}\right) + \text{valeur temps restante}$$
où $\delta t$ est le temps entre le dividende et l'échéance (ou le dividende suivant). On compare ce qu'on gagne (le dividende) à ce qu'on perd (les intérêts sur le strike payé plus tôt et la valeur temps abandonnée).

**Exemple** (`crr_discrete_dividends`) : call américain strike 90, spot 100, 1 an, vol 20 %, dividende de 8 € dans 6 mois → américain **12,78** contre européen **9,79** : la prime d'exercice anticipé vaut 3 €, et l'arbre exerce juste avant le détachement. Seuil de Merton : 8 > 90 × (1 − e^{−0,03×0,5}) = 1,34 → l'exercice peut être optimal.

**Sur un desk** : la veille de chaque gros dividende, les market makers vérifient quels calls ITM leurs clients vont exercer. Un vendeur de call qui oublie peut se faire assigner et perdre le dividende (*dividend play*).

## 5. Le dividende implicite

Par la parité : $C - P = S - PV(\text{div}) - Ke^{-rT}$, donc
$$PV(\text{div})_{implicite} = S - Ke^{-rT} - (C - P)$$

Exemple : $S$ = 100, $K$ = 100, $r$ = 3 %, 1 an, call 8,10, put 7,90 → dividende implicite actualisé **2,76 €**. (En pratique, le chiffre inclut aussi le coût d'emprunt.)

C'est ainsi que les desks marquent leur courbe de dividendes, et qu'on la compare aux **futures sur dividendes** d'Eurex (sur l'Euro Stoxx 50), qui cotent directement les dividendes d'une année donnée.

## 6. Le risque de dividende des books

| Position | Sensibilité aux dividendes |
|---|---|
| Long call / short put | Perd si les dividendes **montent** |
| Long put / short call | Gagne si les dividendes montent |
| Banque émettrice d'autocalls | **Long dividende** structurellement (ses couvertures en delta la rendent sensible) ; elle vend des futures sur dividendes pour se couvrir |

**Mars 2020** : les entreprises ont suspendu leurs dividendes ; les futures sur dividendes de l'Euro Stoxx 50 se sont effondrés, avec de lourdes pertes pour les desks d'exotiques structurellement longs dividende.

## 7. Questions d'entretien

1. **Pourquoi un dividende fait-il baisser le prix d'un call ?** → Le spot baisse du dividende, que le détenteur du call ne touche pas.
2. **Quand exercer un call américain avant l'échéance ?** → Juste avant un dividende suffisamment gros (règle de Merton).
3. **Comment extraire le dividende implicite ?** → Par la parité call-put sur un strike liquide.
4. **Que fait un coût d'emprunt élevé au forward et aux options ?** → Forward plus bas, puts plus chers, calls moins chers.
5. **Pourquoi les desks d'autocalls sont-ils longs dividende ?** → Leurs couvertures delta, à cause des puts down-and-in qu'ils détiennent, les exposent à la baisse du forward ; ils couvrent avec des futures sur dividendes.

## Pour aller plus loin

- Hull, ch. 15 (dividendes dans Black-Scholes-Merton), ch. 11 (exercice anticipé).
- Bouzoubaa & Osseiran, ch. 12 (autocalls et risque de dividende).
