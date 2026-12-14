# Architecture et mode d’emploi

Northstar Quant Lab v0.1 — prototype de recherche.

## 1. Vision et périmètre
Le laboratoire sépare le code financier déterministe des agents IA. L’objectif est de transformer une idée falsifiable en une expérience reproductible, puis en un candidat à une simulation indépendante. La v0.1 ne passe aucun ordre réel.

**Exemple.** Une stratégie est une règle de décision; un robot est le logiciel qui l’applique; un agent IA est un assistant de recherche, pas une preuve d’alpha.

**Contrôle.** Ouvrir README.md; identifier les modules, leur statut et les limites. Aucun rendement cible n’est une promesse.

## 2. Installation sur Mac
Créer un environnement Python isolé, installer les dépendances, puis exécuter les tests avant tout changement. Le jeu synthétique est fourni par un générateur reproductible; aucun abonnement de données n’est nécessaire.

**Exemple.** python3 -m venv .venv ; source .venv/bin/activate ; pip install -e ".[test]" ; pytest -q ; python examples/demo.py --strategy trend

**Contrôle.** Les 15 tests locaux ont passé. Rejouer sur ta machine. Les dépendances ne sont pas verrouillées par hash : figer un environnement avant publication de résultats.

## 3. Données et horodatages
Les données historiques ne doivent jamais informer une décision antérieure à leur disponibilité. Pour un univers multi-actifs, conserver l’historique des constituants, symboles radiés, dates de publication, calendriers, splits et dividendes.

**Exemple.** Le CSV v0.1 utilise une seule série OHLCV, un index date unique croissant, prix positifs et OHLC cohérents. Les sessions synthétiques sont des jours ouvrés génériques, pas un calendrier NYSE.

**Contrôle.** Vérifier la provenance, les droits et la convention d’ajustement. Rejeter les données incomplètes au lieu de les combler silencieusement.

## 4. Du signal à l’ordre
La clôture t produit un poids cible. L’ouverture t+1 fournit le prix d’exécution simulé. Le moteur rapproche cash, quantité, frais et valeur de portefeuille à la clôture. Les signaux de la dernière journée ne sont pas exécutés.

**Exemple.** Si le portefeuille vaut 100 000 USD et le poids est 25 %, la cible est de 25 000 USD avant frais. Les fractions d’actions sont autorisées dans ce modèle, à vérifier chez le broker.

**Contrôle.** Le signal ne lit jamais le futur; le premier jour n’a pas de position. Contrôler le coût et les contraintes de cash.

## 5. Organisation du dépôt
Un monorepo facilite les tests intégrés et la cohérence des interfaces. Séparer northstar/ (code), tests/ (preuves), examples/ (démonstrations), quantconnect/ (adaptateur), agents/ (consignes), docs/ (formation).

**Exemple.** Chaque changement doit être une petite PR avec hypothèse, test, impact et plan de retour arrière.

**Contrôle.** Ne pas publier de secrets ni de données de marché sous licence. Le dépôt GitHub est public : vérifier les droits avant chaque contribution.

## 6. Écosystème technique
LEAN fournit une architecture univers, alpha, portefeuille, risque et exécution. VectorBT sert au criblage vectorisé. Le moteur maison reste volontairement simple pour l’apprentissage et les tests de causalité.

**Exemple.** OpenAI Agents SDK : agents et traces. LangGraph : orchestration persistante et interventions humaines. Microsoft Agent Framework : workflows et intégration Python/.NET.

**Contrôle.** Ne pas intégrer trois frameworks en même temps. Commencer par le moteur déterministe; comparer les sorties d’un second moteur avant toute promotion.

## 7. Contrat de livraison
Le prototype inclut quatre stratégies, quinze tests, un simulateur paper interne, un module de prix théorique d’options et huit rôles IA consultatifs. Le code LEAN est un exemple non compilé en environnement QuantConnect.

**Exemple.** Les prochaines étapes sont l’univers point-in-time, le portefeuille multi-actifs, les options historiques, le broker paper externe, la persistance et la validation indépendante.

**Contrôle.** Les résultats synthétiques ne démontrent aucun alpha; le live reste désactivé.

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
