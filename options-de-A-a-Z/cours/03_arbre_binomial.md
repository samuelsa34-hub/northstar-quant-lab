# Module 03 — L'arbre binomial : comprendre le pricing par réplication

> **Objectif** : comprendre, sur un exemple qu'on peut faire à la main, **pourquoi** le prix d'une option ne dépend pas de la probabilité que le marché monte. C'est l'idée la plus importante de la finance des dérivés.
> **Code** : `optionslab/binomial.py` · **Figure** : `figures/04_binomial_convergence.png`

---

## 1. Intuition

On ne price pas une option en devinant l'avenir. On la price en trouvant **un portefeuille d'actions et de cash qui a exactement le même payoff**. Si ce portefeuille existe, l'option doit coûter le même prix que lui (module 02). Le prix est donc le **coût de fabrication** de l'option.

## 2. Une seule période (le modèle-jouet)

### Schéma

```
                      S u = 110   -> call paie V_u = max(110 - 100, 0) = 10
   S = 100  ------<
                      S d =  90   -> call paie V_d = max( 90 - 100, 0) =  0
           (dt = 1 an, r = 5 %)
```

### Réplication

On cherche $\Delta$ actions et $B$ euros de cash (placés à $r$) tels que :

$$\begin{cases} \Delta\, S u + B e^{r\,dt} = V_u \\ \Delta\, S d + B e^{r\,dt} = V_d \end{cases} \quad\Rightarrow\quad \boxed{\Delta = \frac{V_u - V_d}{S u - S d}}$$

| Variable | Signification | Unité |
|---|---|---|
| $u, d$ | Facteurs de hausse et de baisse | sans unité (ex. 1,1 et 0,9) |
| $V_u, V_d$ | Valeurs de l'option dans chaque état | € |
| $\Delta$ | Nombre d'actions du portefeuille de réplication = **delta** | actions par option |
| $B$ | Cash (négatif = emprunt) | € |
| $dt$ | Longueur de la période | années |

**Exemple numérique** : $\Delta = (10 - 0)/(110 - 90) = 0{,}5$.
$B = (V_u - \Delta S u)\,e^{-r\,dt} = (10 - 55)\,e^{-0{,}05} = -42{,}805$ (on emprunte).
Prix du call = $\Delta S + B = 50 - 42{,}805 =$ **7,1947 €**.

**Vérification** : si le spot monte, le portefeuille vaut 0,5 × 110 − 42,805 × e^{0,05} = 55 − 45 = 10 ✓. S'il baisse : 45 − 45 = 0 ✓.

### La probabilité risque-neutre apparaît toute seule

En réarrangeant :

$$\boxed{V = e^{-r\,dt}\left[p\,V_u + (1-p)\,V_d\right], \qquad p = \frac{e^{(r-q)\,dt} - d}{u - d}}$$

Ici $p = (e^{0,05} - 0{,}9)/(1{,}1 - 0{,}9) = 0{,}7564$ et $e^{-0,05}(0{,}7564 × 10) = 7{,}1947$ ✓.

**Ce que $p$ n'est PAS** : la vraie probabilité de hausse. Que les analystes donnent 90 % ou 10 % de chances à la hausse, le prix reste 7,19 € — parce que la réplication marche **dans les deux états**. $p$ est la probabilité qui rend **l'action actualisée équitable** (martingale) : $S = e^{-r\,dt}[p\,Su + (1-p)\,Sd]$. D'où le nom de **monde risque-neutre** : on fait « comme si » tout le monde était indifférent au risque, et tout actif rapporte $r$.

> **Condition de non-arbitrage** : $d < e^{(r-q)dt} < u$, soit $0 < p < 1$. Sinon l'action domine (ou est dominée par) le cash dans tous les états → arbitrage.

## 3. Plusieurs périodes : l'arbre CRR (Cox-Ross-Rubinstein, 1979)

On découpe $[0, T]$ en $N$ pas de $dt = T/N$ et on calibre $u, d$ sur la volatilité :

$$u = e^{\sigma\sqrt{dt}}, \qquad d = \frac{1}{u}$$

Pourquoi ? Avec ce choix, la variance du log-rendement sur un pas vaut $\approx \sigma^2 dt$ : l'arbre a **la bonne volatilité**. L'arbre est **recombinant** (haut-bas = bas-haut), donc il n'a que $N+1$ nœuds finaux au lieu de $2^N$.

### Algorithme (backward induction)

1. Valeurs finales : $V_{N,j} = \text{payoff}(S\,u^j d^{N-j})$
2. On remonte : $V_{i,j} = e^{-r\,dt}\left[p\,V_{i+1,j+1} + (1-p)\,V_{i+1,j}\right]$
3. **Américaine** : $V_{i,j} = \max\left(V_{i,j},\ \text{valeur d'exercice immédiat}\right)$

### Exemple : put américain, 3 pas (S = K = 100, T = 1, r = 5 %, vol = 20 %)

$u = 1{,}1224$, $d = 0{,}8909$, $p = 0{,}5438$.

```
 t=0          t=1             t=2                   t=3 (échéance)
                                                    141.40 | 0.000
                              125.98 | 0.000
              112.24 | 2.195                        112.24 | 0.000
 100 | 6.500                  100.00 | 4.893
               89.09 | 11.869                        89.09 | 10.905
                               79.38 | 20.621 *EXERCÉ*
                                                     70.72 | 29.278
```

Au nœud $S = 79{,}38$ en $t = 2$ : la valeur de continuation est inférieure à $100 - 79{,}38 = 20{,}62$ → **on exerce**. Le prix (3 pas) est 6,50 ; avec 500 pas, il converge vers **6,0888** contre **5,5735** pour l'européen.

### Convergence

![Convergence](../figures/04_binomial_convergence.png)

Call 100/100/1 an/5 %/20 % : N = 10 → 10,2534 ; N = 50 → 10,4107 ; N = 100 → 10,4306 ; N = 500 → 10,4466 ; BS = **10,4506**. L'erreur décroît en $1/N$ avec des **oscillations** (la position du strike par rapport aux nœuds change avec $N$). Astuces : moyenne des prix pour $N$ et $N+1$, extrapolation de Richardson, ou arbre trinomial (`trinomial_price`).

## 4. Les grecques sont « gratuites » dans l'arbre

- $\Delta \approx \frac{V_{1,1} - V_{1,0}}{S u - S d}$ (premier pas)
- $\Gamma$ = variation de ce delta entre les nœuds du 2e pas
- $\Theta \approx \frac{V_{2,1} - V_{0,0}}{2\,dt}$ (même spot $S\,u\,d = S$, deux pas plus tard)

`crr_price(..., return_greeks=True)` les renvoie.

## 5. Interprétation trading

- **L'arbre EST la stratégie de couverture** : à chaque nœud, le delta dit combien d'actions détenir. Le vendeur d'option qui suit l'arbre termine avec exactement le payoff à livrer.
- Le prix ne dépend ni de la tendance ni de l'opinion : seulement de $S, K, T, r, q$ et **de l'amplitude des mouvements ($\sigma$)**. C'est pourquoi un trader d'options est un **trader de volatilité**.
- Les arbres restent l'outil de référence pour les **américaines** et les **bermudéennes** sur un seul sous-jacent.

## 6. Couverture

Dans l'exemple à une période, le vendeur du call à 7,19 € achète 0,5 action et emprunte 42,8 €. Quoi qu'il arrive, il livre le payoff. Son P&L est **nul** : il gagne sa vie sur la **marge bid/ask**, pas sur la direction.

## 7. En Python

```python
from optionslab.binomial import one_step_replication, crr_price, crr_tree
print(one_step_replication(100, 100, 1.1, 0.9, 0.05, 1.0))
print(crr_price(100, 100, 1, 0.05, 0.2, steps=500, option="put", american=True))  # 6.0888
tree = crr_tree(100, 100, 1, 0.05, 0.2, steps=3, option="put", american=True)
```

## 8. Questions d'entretien

1. **Pourquoi la vraie probabilité de hausse n'intervient-elle pas ?** → Parce que l'option est répliquée dans tous les états : son prix est le coût de la réplication, indépendant des probabilités.
2. **Que vaut $p$ si $r = 0$, $u = 1{,}2$, $d = 0{,}8$ ?** → $p = (1 - 0{,}8)/(0{,}4) = 0{,}5$.
3. **Pourquoi $u = e^{\sigma\sqrt{dt}}$ ?** → Pour que la variance du log-rendement par pas soit $\sigma^2 dt$ : l'arbre reproduit la vol du sous-jacent et converge vers Black-Scholes.
4. **Pourquoi le prix oscille-t-il avec $N$ ?** → Le strike tombe tantôt sur un nœud, tantôt entre deux ; la discrétisation du payoff non lisse crée une erreur alternée.
5. **Comment pricer une bermudéenne avec un arbre ?** → Comme une américaine, mais on n'applique le $\max$ d'exercice qu'aux dates d'exercice autorisées.

## Pour aller plus loin

- Hull, ch. 13 (arbres binomiaux) et ch. 21 (procédures numériques).
- Bouzoubaa & Osseiran, ch. 3.7 (le coût de la couverture) et 3.8 (américaines).
