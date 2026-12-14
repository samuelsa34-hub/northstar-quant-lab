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
