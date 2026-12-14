# V0.4 à V1.0 — Validation, agents et contrôle
## Recherche avancée
Empreinte des données, manifeste d'expérience, splits chronologiques avec gap et sélection imbriquée des paramètres sur validations internes. Les candidats doivent être causaux. Le holdout indépendant reste à réserver par l'opérateur. Stress de coûts, Sharpe glissant, covariance shrinkée et allocation inverse-volatilité. Pas de correction statistique multiple DSR/PBO implémentée.
## Agents
Huit revues séquentielles, contrat JSON, timeout individuel, budget en nombre d'appels et échec fermé. Chaque résultat est journalisé dans la réponse. L'orchestrateur ne fournit aucun outil externe aux agents et n'autorise jamais le live. Un test utilise un faux reviewer; les appels à un vrai modèle, les coûts en tokens et les traces durables restent à valider. Les filtres de secrets et instructions ne sont pas une garantie contre les injections.
## Prop firm
Règles illustratives paramétrables, fuseau IANA, seuils absolus exprimés en fraction du capital initial, drawdown trailing ou statique, latch journalier et total, limite de gross. Le jour démarre à la dernière equity observée, ce qui ne remplace pas un mark exact à minuit. Aucun règlement de prop firm n'est certifié. État de PropGate en mémoire.
## Paper
SQLite WAL, transaction atomique, identifiant d'ordre persistant, rejet de quotes périmées, cash et positions, arrêt persistant et rapprochement. Le simulateur est local et ne contacte aucun broker. Le contrôle prop firm n'est pas encore intégré à chaque transaction; aucun ordre réel.
## Production
Preflight exige des références documentaires, mais ne les authentifie pas. Même lorsque tous les champs sont renseignés, le résultat demande une revue humaine et maintient live_enabled à False. Essai paper externe et sécurité indépendante indispensables.
