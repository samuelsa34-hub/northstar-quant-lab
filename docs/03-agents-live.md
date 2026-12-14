# Agents IA, paper trading, risque et exploitation

Northstar Quant Lab v0.1 — prototype de recherche.

## 1. Les huit agents
Research propose; Equity et Options vérifient les spécificités instruments; Backtest critique les splits et coûts; Risk vérifie les limites; Execution traite les hypothèses d’ordres; Audit conteste les preuves; Portfolio contrôle les concentrations.

**Exemple.** Dans agents.py, chaque rôle est une instruction spécialisée et la fonction review appelle le SDK facultatif. Aucun agent n’est lancé par défaut, ni équipé d’outils de trading.

**Contrôle.** Une sortie LLM est un document non fiable. Exiger une preuve issue du code, un hash des données et une décision humaine indépendante.

## 2. Orchestration et sécurité
Un orchestrateur futur stocke le dossier d’expérience, appelle les spécialistes en lecture seule, limite le budget et consigne leurs sorties. Un développeur génère une branche isolée; les tests déterministes décident si elle est recevable.

**Exemple.** Contrat proposé : hypothesis_id, data_version, code_commit, test_window, metrics, limitations, reviewer_decision. Les modèles ne peuvent ni modifier le risque ni accéder aux clés.

**Contrôle.** Tester les injections dans les documents, les réponses malformées, les hallucinations, les pannes API et la fuite de données. Approbation humaine avant effets externes.

## 3. Risk gate et prop firm
Limites illustratives : poids 25 %, perte quotidienne 2 %, drawdown 5 %. Les contrôles sont effectués sur ouverture et clôture. L’arrêt drawdown reste verrouillé pendant une simulation. La perte réelle peut excéder le seuil.

**Exemple.** Une prop firm peut définir un jour selon un autre fuseau, un trailing drawdown intraday, un seuil basé sur balance ou equity, une news restriction, ou interdire les robots. Ce module n’est pas une certification de challenge.

**Contrôle.** Avant paper, coder le règlement exact et ses exemples limites. En live, vérifier données périmées, exposition agrégée, ordres ouverts, marge, perte latente et kill switch persistant.

## 4. Paper interne et externe
PaperBroker simule achats à ask et ventes à bid, frais, cash et positions long-only. Un identifiant réutilisé avec même payload renvoie le fill initial, avec payload différent il est rejeté. L’état est en mémoire.

**Exemple.** Un vrai broker paper fournit API, identifiants externes, statuts acceptés/rejetés/partiels, annulations, reconnexions et parfois des hypothèses de fill différentes du marché réel.

**Contrôle.** L’adaptateur externe reste à développer. Ajouter persistance, rapprochement ordres/positions, horodatage, gestion du marché fermé et quotes périmées.

## 5. QuantConnect pas à pas
Dans Algorithm Lab, créer un projet Python et copier quantconnect/main.py dans main.py. Le template utilise SPY, SMA20/100 et une décision planifiée cinq minutes après l’ouverture, sur données journalières. Le code interdit le mode live.

**Exemple.** Lancer Build puis Backtest. Comparer les transactions, le benchmark, les frais, le modèle de fill et le journal. Ce template diffère de l’exécution à l’ouverture exacte du moteur local.

**Contrôle.** LEAN n’a pas été exécuté ici. Compiler et tester avant d’utiliser; ne pas supprimer la protection live pour contourner la validation.

## 6. Passage au réel : étapes de contrôle
Le passage se fait par étapes : recherche validée, holdout indépendant, simulation externe, tests de défaillance, vérification contractuelle, revue de sécurité, approbation humaine, puis pilote plafonné. Aucun code de live routing n’est présent.

**Exemple.** Au démarrage, rapprocher cash, positions et ordres ouverts. Si état incohérent ou flux périmé, bloquer les nouveaux ordres; déclencher le plan de sécurité prédéfini. Une liquidation automatique peut créer des risques supplémentaires.

**Contrôle.** Préparer journal d’audit, limites broker et compte, supervision, alertes, procédure manuelle, rollback et stratégie d’arrêt. Tester redémarrage et ordres en double.

## 7. Feuille de route et critères
0.2 portefeuille equity point-in-time; 0.3 options historiques; 0.4 validation avancée; 0.5 orchestration IA; 0.6 paper externe; 1.0 revue et exploitation contrôlée. Voir roadmap.md pour les critères détaillés.

**Exemple.** Ne pas confondre nombre de stratégies avec qualité. Un registre de 100 hypothèses est utile; 100 algorithmes non vérifiés ne constituent pas une infrastructure.

**Contrôle.** Mesurer chaque jalon par les preuves produites : tests, résultats reproductibles, incidents simulés, documentation et audit indépendant.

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
