# NORTHSTAR QUANT LAB
Du backtesting au trading réel — prototype de recherche

## 01 — Vision
Données → signaux → validation → risque → paper → approbation humaine.

## 02 — Périmètre
4 signaux, moteur mono-actif, options théoriques, paper interne, 15 tests locaux.

## 03 — Pipeline
Données | Recherche | Backtest | Risque | Paper | Revue humaine.

## 04 — Données
CSV OHLCV. Univers dynamique, actions corporate et calendriers à ajouter.

## 05 — Trend et Momentum
Croisement SMA20/100 ; rendement 60 jours positif.

## 06 — Reversion et Breakout
Z-score et retour vers moyenne ; franchissement du canal historique.

## 07 — Moteur
Clôture t → ouverture t+1. Cash, positions, coûts illustratifs de 3 bps.

## 08 — Performance
Sharpe à taux nul ; perte depuis sommet ; turnover et coûts.

## 09 — Validation
Blocs indépendants et paramètres fixes ; bootstrap par blocs.

## 10 — Risque
Poids 25 %, perte journalière 2 %, drawdown 5 % : paramètres illustratifs, pas une garantie.

## 11 — Options et Greeks
Spread vertical 100–110 : débit 3, perte -300 USD, gain +700 USD à expiration, hors frais.

## 12 — Options historiques
Bid/ask, multi-jambes, expiration, assignment, contrats ajustés : à construire.

## 13 — Huit agents
Research, Equity, Options, Backtest, Risk, Execution, Audit, Portfolio.

## 14 — Permissions
Sorties IA non fiables → tests → audit → décision humaine. Aucun outil d’ordre.

## 15 — Paper interne
Idempotence des ordres et état en mémoire, sans API de broker.

## 16 — QuantConnect
SPY, SMA20/100, 5 minutes après ouverture. Compilation LEAN à faire. Live interdit.

## 17 — Paper externe
Rapprochement, stockage durable, reconnexion, limites contractuelles, kill switch : à construire.

## 18 — Écosystème
LEAN, VectorBT, OpenAI Agents SDK, LangGraph, Microsoft Agent Framework.

## 19 — Roadmap
Equity multi-actifs → options → validation → agents → paper → revue production.

## 20 — Démarrage
pip install -e '.[test]' ; pytest -q ; python examples/demo.py

## 21 — Multi-asset
Panel open/close, éligibilité point-in-time fournie, momentum transversal et benchmark équipondéré.

## 22 — Options replay
Quotes horodatées, IV par bissection, vertical débiteur européen, entrée et sortie conservatrices.

## 23 — Recherche imbriquée
Sélection sur folds internes ; test externe indépendant, gaps de purge, sensibilité aux coûts.

## 24 — Allocation quantitative
Covariance régularisée et pondération inverse-volatilité. Pas de garantie de diversification future.

## 25 — Agents structurés
Huit revues consultatives, JSON strict, budget par nombre d'appels et timeout. Toute abstention bloque la promotion.

## 26 — Prop firm
Fuseau, perte journalière, trailing ou statique, exposition maximale. Règles illustratives, non certifiées.

## 27 — Registre durable
SQLite, ordres idempotents, contrôle cash, quotes périmées, rapprochement et arrêt persistant.

## 28 — Paper externe
Adaptateur Alpaca paper uniquement ; ordre limite manuel. Tests simulés, aucun appel externe réalisé.

## 29 — Démonstration intégrée
Trois actifs synthétiques, faux reviewers, fill local indépendant, contrôle préalable incomplet.

## 30 — Production
Données réelles, contrats, sécurité et essai externe restent à valider. Live désactivé.
