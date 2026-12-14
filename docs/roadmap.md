# Roadmap et critères d'acceptation

- 0.1 : moteur journalier mono-actif, 4 signaux, risque, options théoriques, simulateur paper, tests et docs.
- 0.2 (à construire) : univers historique US point-in-time, calendriers, corporate actions, benchmark, portefeuille multi-actifs et frais réalistes. Tests de conservation du cash, split, dividende, delisting, survivorship et données manquantes.
- 0.3 : options historiques avec chaînes et quotes horodatées, expiration, assignment, Greeks, spreads multi-jambes, liquidité. Tests de parity, exercice anticipé, contrat ajusté et exécution atomique/risque de jambe.
- 0.4 : registre d'expériences, optimisation nested, embargo/purge si labels chevauchants, DSR/PBO, stress, contrôle des comparaisons multiples. Réplication indépendante sur période intacte.
- 0.5 : orchestration des agents, contrats JSON, traces, contrôle de coût, jeu d'évaluations, injections adversariales, lecture seule. Pas de clé broker pour LLM.
- 0.6 : adaptateur paper externe, persistance, idempotence durable, rapprochement, marché fermé, données périmées, redémarrage, limites agrégées. Validation pendant des régimes distincts; durée et critères fixés avant essai.
- 1.0 : revue sécurité, règles contractuelles prop firm, droits données, tests de charge, monitoring, procédure de reprise et approbation explicite. Aucun live automatique à partir de cette version.

## Catalogue recherche (candidats, pas performances)
Equity : trend SMA/EMA, momentum time-series/cross-section, reversal overnight/intraday, breakout Donchian, pairs cointégrés, residual momentum, earnings drift, low volatility, quality/value, gap fade, VWAP mean reversion. Options : vertical debit/credit, calendar, iron condor, covered call, protective put, volatility risk premium, dispersion, delta hedging. Portefeuille : risk parity, minimum variance, covariance shrinkage, volatility targeting, concentration factorielle. Microstructure : spread, imbalance, participation et impact. Tous sauf les 4 signaux et le payoff vertical sont des pistes à développer.
