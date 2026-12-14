# V0.2 et V0.3 — Multi-actifs et options
## US equity
Le moteur reçoit deux matrices de prix alignées et un masque d'éligibilité fourni par l'utilisateur, connu à la clôture. Le momentum compare les rendements positifs et répartit un poids brut plafonné parmi les meilleurs actifs. Les ventes financent les achats à l'ouverture suivante; le cash est conservé après frais. Le benchmark équipondéré utilise le même calendrier et les mêmes coûts, sans arrêt de drawdown. Les données manquantes sont rejetées : il faut encore un fournisseur historique point-in-time, le traitement des radiations, opérations sur titres et calendriers réels. Pas de short ni levier.
## Options
Les quotes sont horodatées et vérifiées avant utilisation. Le modèle achète à ask et vend à bid, jamais au mid. Le spread vertical débiteur européen est valorisé à la liquidation ou au règlement; le solveur IV inverse Black-Scholes par bissection. Les contrats américains, ajustés et les exécutions non atomiques sont rejetés ou non supportés. Ce composant n'est pas encore un moteur d'historique complet sur chaînes d'options US réelles.
## Validation
Tests de causalité, conservation du cash, éligibilité, quotes futures/périmées, IV et payoff. Les données synthétiques ne démontrent aucun rendement.
