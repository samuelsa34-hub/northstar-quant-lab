# 01 — Fondations financières et mathématiques

## Instruments et flux

Une action représente une participation; une obligation est une créance; un future est un engagement standardisé; une option donne un droit à son acheteur et une obligation éventuelle à son vendeur. Un swap échange des flux définis par contrat. Un ETF est un véhicule, non une stratégie en lui-même.

```mermaid
flowchart LR
    A["Instrument"] --> B["Flux futurs"]
    B --> C["Prix aujourd'hui"]
    C --> D["Position : quantité signée"]
    D --> E["Variation du prix et flux"]
    E --> F["P&L net"]
```

## Rendements

Rendement simple r = P(t)/P(t-1)-1. Rendement logarithmique g = ln(P(t)/P(t-1)). Les log-rendements s'additionnent; les rendements simples se composent par multiplication.

Exemple : 100 → 110 → 99. +10%, puis -10%. Résultat : -1%, pas 0%. Le capital final vaut 100 × 1,10 × 0,90 = 99.

## Position, P&L, points de base

P&L brut = quantité × variation du prix, pour une action sans dividende ni autre flux. Long de 20 actions à 100, sortie à 104 : +80. Short de 20 actions : -80 hors coût d'emprunt. Un bp = 0,01 point de pourcentage = 0,0001 en décimal. Sept bps appliqués à 10 000 de notionnel = 7.

Exposition brute = somme des valeurs absolues des poids. Exposition nette = somme des poids. Long 50% et short 50% : brut 100%, net 0%; le risque n'est pas nul.

## Actualisation

Un flux C reçu dans T années vaut C exp(-rT) sous taux continu constant. À 5% sur un an, 100 futurs valent 95,1229. Le taux et sa convention doivent être indiqués.

## Volatilité et probabilités

La moyenne mesure le centre des rendements; l'écart-type leur dispersion. Sous hypothèses usuelles de rendements quotidiens comparables, volatilité annualisée ≈ écart-type quotidien × sqrt(252). Exemple : 1% quotidien ≈ 15,87% annuel. Les queues épaisses et l'autocorrélation limitent cette approximation.

Une espérance n'est pas une garantie. Si +20 avec probabilité 60% et -30 avec probabilité 40%, l'espérance vaut 0 malgré 60% de succès. Le risque dépend aussi de la taille des pertes.

## Vecteurs et matrices

Un portefeuille est un vecteur de poids w. Les rendements sont un vecteur r et le rendement instantané théorique wᵀr. La matrice de covariance Σ contient les variances sur sa diagonale et les covariances hors diagonale. Le risque quadratique est wᵀΣw. Voir [chapitre risque](05-risk.md).

## Drawdown

Pour des capitaux 100, 120, 90, 110, le maximum historique est 120 à partir de la deuxième observation. Le drawdown à 90 vaut 90/120-1 = -25%. Il faut ensuite +33,33% pour retrouver 120. Un drawdown n'est pas une volatilité.

![Trajectoire de capital et drawdown](figures/drawdown.svg)

[Suivant : stratégies](02-strategies.md) · [Sommaire](README.md)
