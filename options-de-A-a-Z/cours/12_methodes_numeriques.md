# Module 12 — Méthodes numériques : arbres, Monte-Carlo, différences finies

> **Objectif** : savoir pricer une option quand il n'y a pas de formule fermée, choisir la bonne méthode et contrôler sa précision.
> **Code** : `optionslab/binomial.py`, `optionslab/monte_carlo.py`, `optionslab/finite_difference.py` · **Figures** : `04_binomial_convergence.png`, `05_mc_convergence.png`

---

## 1. Quelle méthode pour quel produit ?

| Méthode | Forces | Faiblesses | Produits typiques |
|---|---|---|---|
| **Formule fermée** | Instantané, exact | Rare au-delà des vanilles | Vanilles, digitales, barrières simples, Margrabe |
| **Arbre** (binomial, trinomial) | Intuitif, gère l'exercice anticipé | 1-2 facteurs max, oscillations | Américaines, bermudéennes |
| **Différences finies** (EDP) | Précis, grecques sur toute la grille, américaines | 1-3 facteurs max | Américaines, barrières, vol locale |
| **Monte-Carlo** | N'importe quel payoff, multi-actifs, path-dependent | Lent ($1/\sqrt{M}$), américaines difficiles | Asiatiques, autocalls, worst-of, cliquets |

**Règle** : la **dimension** (nombre de sous-jacents / facteurs) décide. Au-delà de 3, Monte-Carlo est le seul choix réaliste.

## 2. Monte-Carlo

### Principe

$$V_0 = e^{-rT}\,\mathbb{E}^{\mathbb{Q}}[\text{payoff}] \approx e^{-rT}\frac{1}{M}\sum_{j=1}^{M}\text{payoff}^{(j)}$$

Simulation exacte du GBM (pas d'erreur de discrétisation) :
$$S_{t+dt} = S_t\exp\left[\left(r - q - \tfrac{1}{2}\sigma^2\right)dt + \sigma\sqrt{dt}\,Z\right]$$

### Erreur

$$\text{Erreur standard} = \frac{\hat\sigma_{payoff}}{\sqrt{M}}, \qquad \text{IC à 95 \%} = \hat V \pm 1{,}96\,\text{ES}$$

![MC](../figures/05_mc_convergence.png)

Pour diviser l'erreur par 10, il faut **100 fois plus** de trajectoires. D'où l'importance de la **réduction de variance**.

### Réduction de variance

| Technique | Idée | Gain typique |
|---|---|---|
| **Variables antithétiques** | Utiliser $Z$ et $-Z$ : erreurs qui se compensent | ×2 sur les payoffs monotones |
| **Variable de contrôle** | Corriger avec un produit au prix connu : $\hat V_{cv} = \hat V - b(\hat Y - \mathbb{E}[Y])$, $b = \text{Cov}(V,Y)/\text{Var}(Y)$ | ×10 à ×1 000 |
| Importance sampling | Simuler plus souvent les scénarios qui comptent (OTM profonds) | Gros sur les queues |
| Quasi-Monte-Carlo (Sobol) | Points déterministes mieux répartis : erreur ≈ $1/M$ | ×10 |

**Exemple** : asiatique arithmétique (12 fixings, 100/100/1 an/5 %/20 %) avec l'asiatique **géométrique** comme variable de contrôle (formule fermée de Kemna-Vorst : 5,9402) → prix **6,1562**, erreur standard **0,0007** seulement avec 100 000 trajectoires. Sans contrôle, l'erreur serait ~30× plus grande.

### Multi-actifs : la décomposition de Cholesky

Pour simuler des actifs corrélés de matrice $\rho$ : trouver $L$ tel que $LL^\top = \rho$, puis $\tilde Z = LZ$ avec $Z$ indépendants. Pour 2 actifs : $\tilde Z_2 = \rho Z_1 + \sqrt{1-\rho^2}\,Z_2$. → `correlated_gbm_paths`.

### Options américaines : Longstaff-Schwartz (LSM)

À chaque date, pour les trajectoires ITM, on **régresse** le cash-flow futur actualisé sur des fonctions du spot (polynômes) : c'est l'estimation de la **valeur de continuation**. On exerce si la valeur d'exercice la dépasse.

Exemple : put américain 100/100/1 an/5 %/20 % → LSM **6,113**, Crank-Nicolson **6,086**, CRR 500 pas **6,089**. (LSM est légèrement biaisé, il faut une régression soignée et des trajectoires indépendantes pour la frontière et le pricing.)

## 3. Différences finies (EDP)

On discrétise l'EDP de Black-Scholes sur une grille $(S_i, t_n)$ et on remonte le temps depuis le payoff.

| Schéma | Stabilité | Précision | Remarque |
|---|---|---|---|
| Explicite | Conditionnelle ($dt \lesssim dS^2/(\sigma^2 S^2)$) | $O(dt, dS^2)$ | Simple, peut exploser |
| Implicite | Toujours stable | $O(dt, dS^2)$ | Système tridiagonal |
| **Crank-Nicolson** | Toujours stable | $O(dt^2, dS^2)$ | Le standard (oscillations possibles près des payoffs non lisses → quelques pas implicites au départ, *Rannacher*) |

**Américaines** : à chaque pas, $V = \max(V, \text{payoff})$ (projection) ou PSOR.
**Barrières** : imposer $V = 0$ (knock-out) sur la barrière ; placer un nœud **exactement** sur la barrière.

Exemple : call 100/100/1 an/5 %/20 %, grille 400 × 400 → **10,448** contre BS **10,4506**.

## 4. Grecques numériques (« bump and reprice »)

$$\Delta \approx \frac{V(S+h) - V(S-h)}{2h}, \qquad \Gamma \approx \frac{V(S+h) - 2V(S) + V(S-h)}{h^2}$$

- Utiliser des **différences centrées** (erreur $O(h^2)$).
- En Monte-Carlo, **réutiliser les mêmes nombres aléatoires** (*common random numbers*) pour les prix choqués, sinon le bruit domine la grecque.
- Payoffs discontinus (digitales, barrières) : le gamma par bump est instable → méthodes *pathwise* / *likelihood ratio*, ou lissage du payoff (call spread).

## 5. En Python

```python
from optionslab.monte_carlo import mc_european, mc_asian_arithmetic, lsm_american, correlated_gbm_paths
from optionslab.finite_difference import crank_nicolson
print(mc_european(100, 100, 1, 0.05, 0.2))                         # (10.4508, 0.0125)
print(mc_asian_arithmetic(100, 100, 1, 0.05, 0.2, n_fix=12))        # contrôle géométrique
print(lsm_american(100, 100, 1, 0.05, 0.2), crank_nicolson(100, 100, 1, 0.05, 0.2, option="put", american=True))
```

## 6. Questions d'entretien

1. **Comment pricer une option asiatique ?** → Monte-Carlo avec variable de contrôle géométrique (ou approximations de Turnbull-Wakeman / moment matching).
2. **Pourquoi Monte-Carlo est-il mal adapté aux américaines ?** → Il simule vers l'avant alors que la décision d'exercice dépend de la valeur future → régression (LSM).
3. **Comment réduire l'erreur d'un Monte-Carlo par 10 ?** → ×100 trajectoires, ou réduction de variance.
4. **Comment simuler deux actifs corrélés à 0,6 ?** → $Z_2' = 0{,}6\,Z_1 + 0{,}8\,Z_2$.
5. **Avantage de Crank-Nicolson ?** → Stable et précis au second ordre en temps.

## Pour aller plus loin

- Hull, ch. 21 (procédures numériques), ch. 27 (modèles et méthodes numériques avancés).
- Bouzoubaa & Osseiran, ch. 15.6 (pricing des produits mountain range par Monte-Carlo).
