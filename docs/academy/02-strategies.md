# 02 — Passer d'une idée de trading à une stratégie

Une stratégie n'est pas un indicateur. Elle précise la source des données, l'hypothèse, le signal, le portefeuille, le calendrier, les coûts, les critères de sortie et les conditions d'échec.

```mermaid
flowchart LR
    A["Hypothèse économique"] --> B["Données connues à t"]
    B --> C["Score ou prédiction"]
    C --> D["Classement / seuil"]
    D --> E["Poids cibles"]
    E --> F["Ordre simulé"]
    F --> G["P&L et invalidation"]
```

## Momentum : la persistance

On suppose que les titres récemment forts peuvent continuer à surperformer. Dans quantlab, momentum classe P(t-21)/P(t-273)-1; il saute les 21 dernières séances. Un quintile est sélectionné et les cibles sont révisées tous les 21 jours. Les variantes long/short ne sont pas couvertures parfaites.

Exemple de scores fictifs : A 20%, B 10%, C 5%, D -2%, E -8%. Avec un titre par extrémité et 100% brut, A +0,5 et E -0,5 pour un portefeuille dollar-neutre. Si A gagne 4% et E gagne 1%, le rendement brut est 1,5%, non 3%. Un retournement peut inverser les gains.

## Moyennes mobiles et breakout

Une moyenne mobile est la moyenne des derniers prix. Le croisement fast/slow filtre le sens de la tendance. Un breakout Donchian compare le prix actuel aux extrêmes antérieurs (sans inclure le prix actuel dans le seuil). Ce ne sont pas des preuves statistiques de prédiction.

## Mean reversion et pairs trading

On suppose qu'un écart temporaire peut se résorber. L'implémentation pairs utilise log(A/B), sa moyenne et son écart-type roulants. Un z-score élevé peut déclencher short A / long B, et un z-score négatif long A / short B. Le code choisit les deux premières colonnes, avec poids en dollars égaux; aucune preuve de cointégration. La sortie est liée au retour vers le centre.

![Intuition du z-score](figures/pairs.svg)

Si log-ratio = 0,12, moyenne = 0,08, écart-type = 0,02, z = 2. Un franchissement strict de +2 déclenche l'entrée dans la règle par défaut. À z=2 exactement, pas de nouvelle entrée short. Si la relation structurelle change, la réversion peut échouer.

## Facteurs, carry et volatilité

Value = valeur comptable par action / prix; earnings momentum utilise des surprises standardisées; un multifactor combine des rangs. Les données doivent être celles connues à la date du signal. Carry désigne un portage observable (différentiel de taux, roll ou autre selon instrument); il ne se confond pas avec le rendement passé. L'inverse-vol pondère selon 1/σ et ne tient pas compte des corrélations.

## Machine learning

KNN compare les features présentes à des observations historiques et moyenne les rendements futurs associés. Les labels historiques doivent être complètement connus avant la prédiction. Standardiser sur l'entraînement seulement, ne jamais apprendre sur l'échantillon final. Le modèle du dépôt est une expérience simple, pas une IA à performance validée.

## Appliquer au code

[Registre](../../quantlab/strategies/__init__.py) · [Equity](../../quantlab/strategies/equity.py) · [Trend](../../quantlab/strategies/trend.py) · [StatArb](../../quantlab/strategies/statarb.py) · [KNN](../../quantlab/strategies/ml.py) · [Carry](../../quantlab/strategies/cross_asset.py). Les 24 fiches originales sont dans [courses.py](../../quantlab/courses.py). Dix-huit méthodes sont exécutables sur prix seuls; six demandent d'autres entrées.

[Suivant : backtesting](03-backtesting.md) · [Sommaire](README.md)
