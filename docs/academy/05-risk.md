# 05 — Risque et construction de portefeuille

## Corrélation et diversification

Pour deux actifs pondérés à 50%, volatilités 20% et 10%, le risque est :

$$\sigma_p=\sqrt{w_A^2\sigma_A^2+w_B^2\sigma_B^2+2w_Aw_B\rho\sigma_A\sigma_B}$$

Si ρ=1 : 15%. Si ρ=0 : 11,18%. Si ρ=-1 : 5%. La corrélation peut changer fortement durant une crise. Une corrélation faible ne supprime pas le risque de liquidité.

![Volatilité selon la corrélation](figures/diversification.svg)

## Optimisation

Le portefeuille minimum variance long-only résout min wᵀΣw, sous somme(w)=1 et 0≤w≤1. Avec deux actifs indépendants, variances 0,01 et 0,04, le minimum est w=(0,8;0,2). Cela n'optimise pas l'espérance de rendement. Les poids dépendent d'une covariance estimée et peuvent être instables.

## Risques à distinguer

- Marché : spot, taux, volatilité, corrélation.
- Crédit : défaut, changement de spread.
- Liquidité : coût de sortie, gaps, spread, impact.
- Modèle : mauvaise hypothèse, calibration ou approximation.
- Opérationnel : données erronées, double ordre, API, rapprochement.
- Financement : levier, marge et emprunt de titres.

```mermaid
flowchart TD
    A["Signal"] --> B["Poids cibles"]
    B --> C["Contrôles gross / net / concentration"]
    C --> D["Stress et limites"]
    D --> E{"Conforme ?"}
    E -->|Non| F["Bloquer ou réduire selon règle documentée"]
    E -->|Oui| G["Simulation / paper autorisé"]
    G --> H["Rapprochement et contrôle"]
```

Les limites de simulation ne sont pas des garanties d'exécution ou de perte maximale. VaR historique à 95% estime un quantile; ES estime la perte moyenne de la queue. Les queues observées sur peu de jours sont bruitées; compléter par stress historiques et hypothétiques.

Sources : [risk.py](../../quantlab/risk.py), [portfolio.py](../../northstar/portfolio.py), [readiness.py](../../northstar/readiness.py).

[Suivant : mathématiques avancées](06-mathematics.md) · [Sommaire](README.md)
