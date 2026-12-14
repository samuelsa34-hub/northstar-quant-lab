# Recherche quantitative, US equities et options

Northstar Quant Lab v0.1 — prototype de recherche.

## 1. Formuler une hypothèse
Une hypothèse doit identifier le mécanisme économique, l’univers, la fréquence, la période, le signal, le coût attendu, les risques et les conditions d’invalidation. Préenregistrer les paramètres et le benchmark.

**Exemple.** Une tendance persistante peut justifier une exposition lorsque SMA20 dépasse SMA100. Le signal est calculé à la clôture; le test n’implique aucune rentabilité future.

**Contrôle.** Comparer au cash et à un buy-and-hold du même actif, à risque comparable; ne pas choisir uniquement le meilleur Sharpe.

## 2. Quatre stratégies exécutables
Trend : moyenne courte > longue. Momentum : rendement sur 60 séances positif. Reversion : entrée si z-score < -1,5, sortie lorsque z-score dépasse -0,2. Breakout : clôture au-dessus du plus haut des 55 séances précédentes, sortie sous le plus bas des 20 séances précédentes.

**Exemple.** Tous les signaux produisent 0 ou 1. Le moteur de risque plafonne à 25 % par défaut; paramètres pédagogiques, pas optimisés. Le breakout décale les extrema pour ne pas inclure la séance courante.

**Contrôle.** Vérifier la causalité en tronquant l’historique : les signaux passés doivent être identiques. Les stratégies sont long/cash et mono-actif.

## 3. Backtest et frictions
L’équité est cash + quantité × prix. Le coût par transaction est 3 points de base du notionnel dans l’exemple. Un aller-retour à taille constante coûte environ 6 bps, hors autres frictions.

**Exemple.** Pour 25 000 USD échangés : 25 000 × 0,0003 = 7,50 USD. Les ordres sont exécutés à l’ouverture suivante. Le coût agrégé n’est pas un véritable modèle de carnet.

**Contrôle.** Tester coûts doublés/triplés, spreads, fills partiels, impact, borrow et latence. La v0.1 n’implémente pas short, marge, ou impact dépendant du volume.

## 4. Mesures et statistiques
Sharpe annualisé = moyenne des rendements journaliers / écart-type × racine de 252; taux sans risque supposé nul. Drawdown = 1 - equity / sommet courant, sommet initial compris. Un Sharpe indéfini est renvoyé null.

**Exemple.** Un portefeuille de 100 000 à 104 000 puis 98 000 perd 5,77 % depuis son sommet, même si sa perte depuis l’origine est 2 %. Les métriques résument un échantillon, pas une loi future.

**Contrôle.** Examiner les rendements, turnover, coûts, concentration, événements extrêmes et incertitude. Aucun seuil unique ne suffit.

## 5. Validation hors échantillon
Le walk-forward v0.1 utilise des paramètres fixes, un historique de chauffe, puis des blocs tests chronologiques indépendants. Les positions et le capital sont réinitialisés à chaque bloc; ne pas concaténer naïvement les résultats comme un portefeuille continu.

**Exemple.** Le bootstrap de blocs échantillonne des séquences contiguës pour préserver une partie de la dépendance temporelle. Il ne crée ni crises nouvelles ni garanties. Le rapport donne un quantile de rendement et de drawdown.

**Contrôle.** Conserver un holdout final intact. Si optimisation future : nested validation, purge/embargo pour labels chevauchants, registre des essais, DSR/PBO et réplication.

## 6. Options : prix et Greeks
Black-Scholes européen : modèle théorique avec taux, volatilité, maturité et dividende continu. Delta mesure la sensibilité au spot, gamma la variation du delta, vega ici la variation de prix pour un point de volatilité.

**Exemple.** Un call à strike 100 acheté et un call à strike 110 vendu avec débit net 3 USD donnent, pour multiplicateur 100, -300 USD sous 100 et +700 USD au-dessus de 110 à expiration, hors frais et exercice anticipé.

**Contrôle.** Les options US sont souvent américaines; utiliser un modèle approprié, vérifier exercice, dividende, assignment, contrats ajustés et multiplicateur. Aucun backtest de chaînes options n’est livré.

## 7. Options : futur moteur de backtest
Stocker les chaînes disponibles à chaque instant, bid/ask, timestamp, maturité, strike, type, multiplicateur, open interest disponible, et sous-jacent synchronisé. Définir les règles de sélection sans regarder les contrats futurs.

**Exemple.** Un spread exige une exécution multi-jambes. Modéliser achat à ask, vente à bid, commissions, leg risk, expiration, assignment et liquidation. Un prix mid seul peut surestimer fortement la performance.

**Contrôle.** Comparer à un scénario conservateur et à des prix de marché indépendants; rejeter les quotes périmées ou croisées. Pas d’options nues dans un premier pilote.

## Références
- [LEAN / Algorithm Framework](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/overview)
- [LEAN code source](https://github.com/QuantConnect/Lean)
- [QuantConnect paper trading](https://www.quantconnect.com/docs/v2/cloud-platform/live-trading/brokerages/quantconnect-paper-trading)
- [Alpaca paper trading](https://docs.alpaca.markets/us/docs/paper-trading)
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
- [LangGraph](https://github.com/langchain-ai/langgraph)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [VectorBT](https://github.com/polakowo/vectorbt)
- [Bailey et al., Probability of Backtest Overfitting](https://escholarship.org/uc/item/4w1110bb)
