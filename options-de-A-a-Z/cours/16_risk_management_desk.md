# Module 16 — Gérer un book d'options comme sur un desk

> **Objectif** : savoir lire et piloter un **portefeuille** d'options : grecques agrégées, matrices de scénarios, P&L explain, VaR, limites, routine quotidienne.
> **Code** : `optionslab/risk.py` (`Book`, `Position`) · **Figure** : `figures/15_matrice_scenarios.png`

---

## 1. La journée d'un trader d'options

| Heure | Tâche |
|---|---|
| 7h00 | **P&L explain** de la veille : chaque euro est attribué à delta, gamma, vega, theta… L'inexpliqué est investigué. |
| 7h30 | Revue des **risques** : grecques agrégées, matrices spot × vol, concentration par strike/échéance, événements du jour (BCE, résultats, dividendes). |
| 8h00-17h30 | Cotation, exécution des flux clients, **re-couverture** (delta à seuils, gamma/vega avec des options), gestion des échéances. |
| 17h30 | Marquage de la **surface de vol** (fin de journée), contrôle des positions et des limites. |
| Échéance (3e vendredi) | Gestion du **pin risk**, exercices, assignations, roll des positions. |

## 2. Les grecques d'un book (unités desk)

| Grecque book | Définition | Pourquoi cette unité |
|---|---|---|
| **Delta** (actions) / **cash delta** (€) | $\sum q_i\,m_i\,\Delta_i$ (× $S$) | Additionnable entre sous-jacents en € |
| **Gamma 1 %** (€) | Variation du cash delta pour +1 % de spot : $\Gamma S^2/100$ | Dit combien il faudra trader si le marché bouge de 1 % |
| **Vega** (€/pt) | Par maturité (bucket 1M, 3M, 6M, 1Y, 2Y+) | Les points de la courbe bougent différemment |
| **Theta** (€/jour) | | Le « loyer » du book |
| **Vanna, volga** | | Risques de skew et de convexité de vol |
| **Rho, dividende** | Par devise / par année de dividende | Produits longs |

**Règle d'agrégation** : on ne peut pas additionner des vegas de sous-jacents différents sans modèle (corrélation des vols) ; on les présente par sous-jacent, puis en « vega pondéré » (par la vol relative ou la racine du temps).

## 3. Les matrices de scénarios

Les grecques sont **locales**. Pour voir le risque réel, on **revalorise complètement** (*full revaluation*) le book sur une grille de chocs :

```
                    Choc de spot
                 -20%   -10%   -5%    0    +5%   +10%
Choc de vol -5    ...
             0    ...
            +5    ...
           +10    ...
           +20    ...
```

![Matrice](../figures/15_matrice_scenarios.png)

L'exemple du put spread 1x2 vendu (module 11, cas 4) montre une perte modérée jusqu'à −10 % et **explosive au-delà de −20 %** avec un choc de vol : invisible dans les grecques à 100. Les limites des desks sont souvent exprimées en **perte maximale sur la matrice** plutôt qu'en grecques.

**Scénarios historiques** à rejouer : krach d'octobre 1987, 2008 (Lehman), août 2015 (Chine), février 2018 (« Volmageddon », explosion des ETP short VIX), mars 2020 (Covid), août 2024 (débouclage du carry yen).

## 4. Le P&L explain

$$\text{P\&L} \approx \Delta\,dS + \tfrac{1}{2}\Gamma\,dS^2 + \sum_k \mathcal{V}_k\,d\sigma_k + \Theta\,dt + \text{Vanna}\,dS\,d\sigma + \tfrac{1}{2}\text{Volga}\,d\sigma^2 + \rho\,dr + \text{nouveaux deals} + \text{inexpliqué}$$

Voir le cas 12 du module 11 : expliqué +2 572 €, réel +2 463 €, inexpliqué −109 €.

**Sources d'inexpliqué** : grecques d'ordre supérieur (gros mouvements), mauvais marquage de la vol, dividende modifié, deal mal booké, changement de modèle ou de paramètres, effets de calendrier (theta du week-end).

## 5. VaR et Expected Shortfall d'un book d'options

- **VaR delta-normale** : $\text{VaR} = z_\alpha \times |\text{cash delta}| \times \sigma_{jour}$ → **fausse** pour les options (ignore gamma et vega).
- **VaR delta-gamma** : ajoute ½Γ dS² (approximation de Cornish-Fisher).
- **VaR historique en full revaluation** : on rejoue les 250-500 derniers jours de variations de spot **et de vol** sur le book actuel, on trie les P&L et on prend le quantile (`Book.historical_var`). Standard réglementaire ; l'**Expected Shortfall** (moyenne des pertes au-delà de la VaR, 97,5 %) l'a remplacée dans FRTB.
- Un book **short gamma** a une distribution de P&L **asymétrique à gauche** : la VaR sous-estime le risque, l'ES est plus parlant.

## 6. Limites typiques d'un desk

| Limite | Exemple |
|---|---|
| Delta | ±5 M€ de cash delta par sous-jacent |
| Gamma 1 % | ±2 M€ |
| Vega par bucket | ±200 k€/pt par maturité |
| Matrice de stress | Perte max 10 M€ au pire scénario |
| VaR / ES | 3 M€ / 5 M€ à 1 jour |
| Concentration | % de l'open interest d'une série, nominal sur une barrière |
| Pin risk | Gamma short max à J-2 de l'échéance |

## 7. Risques non captés par les grecques

- **Liquidité** : peut-on déboucler ? (spread bid/ask en vol, profondeur du carnet).
- **Modèle** : le prix dépend-il du modèle ? (réserves de modèle).
- **Contrepartie** (OTC) : CVA, collatéral.
- **Opérationnel** : exercice oublié, mauvaise saisie de quotité, échéance mal paramétrée.
- **Dividendes et événements sur titres** (OST) : splits, dividendes exceptionnels, OPA (la vol s'effondre, l'action converge vers le prix d'offre).

## 8. En Python

```python
from optionslab.risk import Book, Position
book = Book([Position("call", 50, 100, 0.25, 0.20), Position("put", -20, 90, 0.25, 0.26),
             Position("stock", -2000)], S=100)
print(book.greeks())
M, spots, vols = book.scenario_matrix()
print(book.pnl_explain(S_new=103, dvol=0.02, dt_days=1))
```

## 9. Questions d'entretien

1. **Pourquoi une VaR delta-normale est-elle dangereuse pour un book d'options ?** → Elle ignore la convexité (gamma) et la vol (vega) ; pour un short gamma, elle sous-estime les pertes.
2. **Qu'est-ce que le P&L explain et pourquoi est-il important ?** → Attribuer le P&L aux facteurs de risque ; détecter erreurs de marquage/booking et risques non suivis.
3. **Tu as un vega de +500 k€ sur le 1 an et −500 k€ sur le 1 mois. Es-tu neutre en vol ?** → Non : tu es long la pente de la structure par terme. Les vols courtes bougent plus que les longues.
4. **Quels scénarios de stress choisirais-tu pour un book short put ?** → Krach + choc de vol + choc de skew + gap d'ouverture.

## Pour aller plus loin

- Hull, ch. 19 (couverture en pratique), ch. 22 (VaR et expected shortfall), ch. 37 (leçons des mésaventures des marchés dérivés).
- Bouzoubaa & Osseiran, ch. 5.8 (sensibilités multi-actifs).
