# Module 04 — Le minimum de calcul stochastique : brownien, Itô, GBM

> **Objectif** : comprendre d'où vient le terme $-\sigma^2/2$, pourquoi les prix sont log-normaux et pourquoi le **gamma** est la contrepartie du **theta**. Sans formalisme inutile.
> **Code** : `optionslab/monte_carlo.py` (`gbm_paths`) · **Figure** : `figures/14_gbm_paths.png`

---

## 1. Intuition

Quand on fait tendre le pas de l'arbre binomial vers 0, la marche aléatoire devient un **mouvement brownien**. Le spot devient une trajectoire continue mais infiniment « nerveuse ». Pour manipuler des fonctions de ce spot (le prix d'une option !), il faut une règle de dérivation adaptée : le **lemme d'Itô**.

## 2. Le mouvement brownien $W_t$

Propriétés :
1. $W_0 = 0$ ;
2. accroissements indépendants ;
3. $W_{t+dt} - W_t \sim \mathcal{N}(0, dt)$ : **la variance croît comme le temps, l'écart-type comme $\sqrt{dt}$**.

Conséquence clé : $(dW)^2 = dt$ (au sens où sa moyenne vaut $dt$ et sa variance est négligeable). C'est la seule « règle bizarre » à retenir. Elle explique la **règle de la racine du temps** : une vol annuelle de 20 % correspond à une vol quotidienne de $20\,\%/\sqrt{252} \approx 20\,\%/16 = 1{,}25\,\%$ (**règle des 16**).

## 3. Le mouvement brownien géométrique (GBM)

Modèle de Black-Scholes pour le spot :

$$\boxed{\frac{dS}{S} = \mu\,dt + \sigma\,dW}$$

| Terme | Signification | Unité |
|---|---|---|
| $dS/S$ | Rendement instantané | sans unité |
| $\mu$ | Rendement espéré (*drift*) | /an |
| $\sigma$ | Volatilité : écart-type annualisé des rendements | /√an (on dit « 20 % ») |
| $dW$ | Choc aléatoire, $\mathcal{N}(0, dt)$ | √an |

![Trajectoires](../figures/14_gbm_paths.png)

## 4. Le lemme d'Itô (la formule de Taylor du hasard)

Pour une fonction $f(S, t)$ :

$$df = \frac{\partial f}{\partial t}dt + \frac{\partial f}{\partial S}dS + \frac{1}{2}\frac{\partial^2 f}{\partial S^2}(dS)^2, \qquad (dS)^2 = \sigma^2 S^2\,dt$$

**Pourquoi un terme de second ordre ?** En calcul classique, $(dS)^2$ est négligeable. Ici $(dS)^2 \approx \sigma^2 S^2 dt$ est du même ordre que $dt$ : on ne peut pas le jeter. **Ce terme, c'est le gamma** ($\partial^2 f/\partial S^2$). Toute la convexité des options vient de là.

### Application 1 : $f = \ln S$

$$d\ln S = \left(\mu - \frac{\sigma^2}{2}\right)dt + \sigma\,dW$$

D'où la solution exacte :

$$\boxed{S_T = S_0 \exp\left[\left(\mu - \tfrac{\sigma^2}{2}\right)T + \sigma\sqrt{T}\,Z\right], \quad Z\sim\mathcal{N}(0,1)}$$

- $\ln S_T$ est **normal** → $S_T$ est **log-normal** (jamais négatif, asymétrique à droite).
- $E[S_T] = S_0 e^{\mu T}$ mais la **médiane** vaut $S_0 e^{(\mu - \sigma^2/2)T}$ : plus basse. Le $-\sigma^2/2$ est la **correction de convexité** (inégalité de Jensen : la moyenne géométrique est sous la moyenne arithmétique).

**Exemple** : $S_0 = 100$, $\mu = r = 3\,\%$, $\sigma = 20\,\%$, $T = 1$ → $E[S_T] = 103{,}05$, médiane $= 101{,}01$.

> **Intuition du $-\sigma^2/2$** : +10 % puis −10 % ne ramène pas à 100 mais à 99. La volatilité « mange » le rendement composé. Plus c'est volatil, plus l'écart entre moyenne arithmétique et rendement composé est grand.

### Application 2 : le P&L d'une option couverte (le cœur du trading)

Prends une option $V(S,t)$ et couvre-la avec $-\Delta = -\partial V/\partial S$ actions. Itô donne :

$$d(V - \Delta S) = \underbrace{\Theta\,dt}_{\text{temps}} + \underbrace{\tfrac{1}{2}\Gamma\,(dS)^2}_{\text{convexité}}$$

Le terme en $dS$ a disparu (c'est le but du hedge). Il ne reste **que** le temps et le carré du mouvement. Si on impose que ce portefeuille sans risque rapporte $r$ (non-arbitrage), on obtient **l'EDP de Black-Scholes** (module 05) et la relation fondamentale :

$$\Theta + \tfrac{1}{2}\sigma^2 S^2 \Gamma \approx 0 \quad (r = q = 0)$$

**Le theta paie le gamma.** Acheter une option = acheter de la convexité ($\Gamma > 0$) et payer un loyer quotidien ($\Theta < 0$). Module 10.

## 5. Le monde risque-neutre

Sous la probabilité risque-neutre $\mathbb{Q}$ (celle de l'arbre, module 03), le drift $\mu$ est remplacé par $r - q$ :

$$\frac{dS}{S} = (r - q)\,dt + \sigma\,dW^{\mathbb{Q}}$$

et **tout prix est une espérance actualisée** :

$$\boxed{V_0 = e^{-rT}\,\mathbb{E}^{\mathbb{Q}}\left[\text{payoff}(S_T)\right]}$$

C'est la base du Monte-Carlo (module 12) : simuler sous $\mathbb{Q}$, moyenner, actualiser.

**Pourquoi peut-on remplacer $\mu$ par $r$ ?** Parce que l'option est répliquée par l'action + cash ; le prix ne dépend que de ce que coûte la réplication, et le théorème de Girsanov dit qu'on peut changer de probabilité en modifiant le drift **sans toucher à la volatilité**. La vol est la seule chose qu'on ne peut pas « changer de monde » : c'est pour ça qu'elle est le paramètre central.

## 6. En Python

```python
from optionslab.monte_carlo import gbm_paths
import numpy as np
paths = gbm_paths(100, T=1, r=0.03, sigma=0.2, steps=252, n_paths=200_000, seed=1)
ST = paths[:, -1]
print(ST.mean(), np.median(ST))      # ≈ 103.05 et ≈ 101.01
lr = np.diff(np.log(paths), axis=1)
print(lr.std() * np.sqrt(252))       # ≈ 0.20 : on retrouve la vol
```

## 7. Questions d'entretien

1. **Pourquoi les prix sont-ils supposés log-normaux plutôt que normaux ?** → Les rendements composés s'additionnent (log), le prix ne peut pas être négatif, et la distribution est asymétrique à droite.
2. **D'où vient le $-\sigma^2/2$ ?** → Du terme d'Itô appliqué à $\ln S$ : la convexité du log (Jensen).
3. **Vol annuelle 32 %, quel mouvement quotidien « normal » ?** → 32 %/16 = 2 %.
4. **Pourquoi le drift réel $\mu$ n'apparaît-il pas dans le prix ?** → Réplication / changement de mesure : sous $\mathbb{Q}$ le drift est $r - q$, la vol est inchangée.
5. **Quel est le lien entre gamma et theta ?** → Pour une position couverte, $\Theta \approx -\frac{1}{2}\sigma^2 S^2 \Gamma$ : le temps qui passe coûte exactement ce que rapporte la convexité si la vol réalisée égale la vol implicite.

## Pour aller plus loin

- Hull, ch. 14 (processus de Wiener et lemme d'Itô) et ch. 28 (martingales, changements de mesure et de numéraire).
- Bouzoubaa & Osseiran, ch. 3.4 (hypothèses du modèle de Black-Scholes).
