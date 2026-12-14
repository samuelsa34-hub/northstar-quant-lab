# Manuel opérationnel — paper et préparation production
## 1. Démonstration
Installer le paquet, exécuter pytest -q puis python examples/full_pipeline.py. L'exemple utilise trois actifs synthétiques, un faux reviewer qui s'abstient, un registre SQLite temporaire et un preflight incomplet. Ce ne sont pas des décisions de marché.
## 2. Paper externe
PaperAdapter cible exclusivement https://paper-api.alpaca.markets/v2, interdit les redirections, vérifie le marché ouvert et le cash ou les positions avant un ordre limite journalier de taille entière. L'opérateur doit explicitement autoriser la soumission paper. Aucun appel n'est effectué par les exemples ou tests. En cas de timeout de POST, rechercher l'ordre par client ID avant toute nouvelle tentative. Les vérifications locales ne garantissent pas la disponibilité effective du cash (ordres ouverts, fills concurrents). Rapprochement et limites agrégées restent à intégrer à l'adaptateur.
## 3. Checklist de sécurité
Ne jamais commiter de clés ni de données propriétaires; utiliser une configuration paper séparée. Ne jamais donner accès au broker à un LLM. Conserver identifiants d'ordres, état, horodatage et résultats de rapprochement. En cas d'incertitude, bloquer les nouveaux ordres et examiner les positions manuellement.
## 4. Exercices
Simuler un redémarrage du registre SQLite, un ID conflictuel, un marché fermé, une quote périmée, une divergence de cash et un arrêt journalier. Les tests actuels couvrent une partie de ces scénarios; ils ne remplacent pas une validation externe.
## 5. Production
Aucun routage réel. Preflight exige des preuves documentaires non authentifiées et refuse systématiquement le live. Pour une future validation indépendante, vérifier données historiques point-in-time, règles de la prop firm, historique options US, gestion d'exercice, sécurité, monitoring et essai paper externe. Les modules sont des prototypes et ne constituent pas une certification.
