# Agents consultatifs
Le code northstar/agents.py définit huit spécialistes et une fonction asynchrone review via le SDK OpenAI optionnel. Aucun agent n'est lancé automatiquement. Pour tester avec un compte API distinct, installer pip install -e '.[ai]', définir la clé via l'environnement, choisir un modèle disponible et fournir un dossier expurgé. Ne jamais coller de clés ni de données sous licence dans le prompt. Les réponses sont des hypothèses non fiables tant qu'elles ne sont pas reproduites par le moteur déterministe.

```python
import asyncio, os
from northstar.agents import review
print(asyncio.run(review('audit', 'Résumé anonymisé du backtest...', os.environ['NORTHSTAR_MODEL'])))
```
Orchestration cible : recherche → revue equity/options → code isolé → backtest → risque → audit → approbation humaine. Pas de droit d'ordre, pas d'écriture sur main, budget et traces à configurer avant utilisation. Claude ou autres modèles peuvent effectuer une revue indépendante via un adaptateur futur; aucun appel Claude intégré actuellement.
