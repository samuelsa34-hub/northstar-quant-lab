# 04 — Options, futures, taux, crédit et produits exotiques

## Payoff, prime et prix

Pour une option européenne à échéance T, call = max(S_T-K,0), put = max(K-S_T,0). Le P&L de l'acheteur à échéance est le payoff moins la prime initiale, si on ignore le financement. Un contrat peut porter sur plusieurs unités. Les graphiques ci-dessous sont par unité.

![Six stratégies d'options](figures/payoffs.svg)

Un call de strike 100 acheté 6 vaut 15 à échéance si spot=115; P&L=9. Le point mort est 106. Un straddle de strike 100 coûtant 11 atteint ses points morts à 89 et 111. Un short call nu a une perte théoriquement illimitée. Une option vendue n'est pas un revenu garanti.

## Prix avant échéance : Black-Scholes-Merton

Sous hypothèses de diffusion lognormale, taux r, rendement de dividende q, volatilité constante σ, l'absence d'arbitrage donne :

$$d_1=\frac{\ln(S/K)+(r-q+\sigma^2/2)T}{\sigma\sqrt T},\quad d_2=d_1-\sigma\sqrt T$$

$$C=S e^{-qT}N(d_1)-K e^{-rT}N(d_2)$$

N est la fonction de répartition de la loi normale standard. La parité call-put européenne est C-P=S exp(-qT)-K exp(-rT). La probabilité risque-neutre n'est pas une probabilité historique de gain.

Exemple S=K=100, T=1, r=5%, q=0, σ=20% : call ≈10,4506 et put ≈5,5735; différence ≈4,8771.

```mermaid
flowchart LR
    S["Spot, strike, T, taux, vol, dividende"] --> B["Modèle BSM"]
    B --> P["Prime théorique"]
    B --> G["Greeks"]
    P --> I["Inversion si prime observée"]
    I --> V["Volatilité implicite"]
    V --> R["Scénarios et couverture"]
```

## Greeks et couverture

Delta : sensibilité au spot. Gamma : variation du delta quand le spot change. Vega : sensibilité à la volatilité; le code retourne le vega par point de vol. Theta : sensibilité au passage du temps, par jour calendaire dans quantlab. Rho : sensibilité au taux, par point de pourcentage. Une approximation locale est ΔV ≈ Δ·ΔS + ½Γ·(ΔS)^2 + Vega·Δvol + Theta·Δt, avec unités cohérentes. Les chocs importants exigent un repricing complet.

Couverture delta : pour un call vendu de delta 0,6, détenir 0,6 unité de sous-jacent par option unitaire. Gamma modifie delta lorsque le prix bouge. Rebalancer coûte de l'argent et laisse un risque résiduel. Voir [hedging.py](../../quantlab/pricing/hedging.py).

## Arbre binomial et Monte Carlo

```mermaid
flowchart LR
    A["S0"] --> B["S0 u"]
    A --> C["S0 d"]
    B --> D["S0 u²"]
    B --> E["S0 ud"]
    C --> E
    C --> F["S0 d²"]
    D --> G["Payoff"]
    E --> G
    F --> G
```

L'arbre CRR revient depuis les payoffs futurs en actualisant une espérance risque-neutre. Pour une option américaine, comparer à chaque noeud exercice immédiat et continuation. Monte Carlo simule des trajectoires puis moyenne les payoffs actualisés; son erreur statistique décroît approximativement comme 1/sqrt(nombre de trajectoires), hors biais de discrétisation.

## Taux, courbes et crédit

Une obligation régulière vaut la somme actualisée des coupons et du nominal. À coupon égal au yield sous conventions identiques, prix au pair. DV01 donne une sensibilité locale à 1 bp, dont le signe doit être précisé. Pour les swaps, le modèle quantlab utilise une seule courbe et des périodes régulières; il ne représente pas les conventions OIS multicourbes complètes.

```mermaid
flowchart LR
    A["Taux par observés / hypothèses"] --> B["Bootstrap"]
    B --> C["Facteurs d'actualisation"]
    C --> D["Taux zéro"]
    C --> E["Taux forward"]
    C --> F["Prix swap / DV01"]
    F --> G["Swaption"]
```

CDS : jambe de prime contre protection sur défaut. Dans le modèle simplifié, Q(t)=exp(-λt), où λ est l'intensité constante. λ=2% pendant 5 ans donne survie ≈90,48%. Ce modèle ignore notamment la prime courue sur défaut.

## Produits exotiques

![Comparaison des chemins et fixings](figures/exotics.svg)

Asian : moyenne des fixings. Barrier : dépend du franchissement. Lookback : dépend du min/max. Digital : versement fixe sous condition. Un même prix terminal peut avoir des payoffs différents selon la trajectoire. Les simulations du dépôt utilisent des fixings discrets; pas de calibration complète ni de surveillance continue.

Sources : [pricing/options.py](../../quantlab/pricing/options.py), [payoffs.py](../../quantlab/pricing/payoffs.py), [advanced.py](../../quantlab/pricing/advanced.py), [curves.py](../../quantlab/pricing/curves.py), [credit.py](../../quantlab/pricing/credit.py), [13 fiches Hull](../../quantlab/hull_lessons.py). Références théoriques : Hull; Kakushadze et Serur, chapitre options.

[Suivant : risque](05-risk.md) · [Sommaire](README.md)
