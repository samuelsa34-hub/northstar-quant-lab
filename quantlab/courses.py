"""Original pedagogical summaries; reference IDs refer to the SSRN manuscript sections."""
COURSES={
'Price momentum':('3.1','Persistance des tendances relatives.','P[t-21]/P[t-273]-1','Classer les titres; acheter le meilleur quintile, réviser tous les 21 jours. Variante long/short.','Retournement brutal, biais de survivance, rotation.'),
'Low volatility':('3.4','Privilégier les titres historiquement moins instables.','score = -std(r,126)','Acheter le quintile le moins volatil; réviser mensuellement.','Concentration défensive et sous-performance en rallye.'),
'Residual momentum':('3.7','Isoler le momentum non expliqué par le marché.','e = r - beta * r_market; score = mean(e)/std(e)','Long des scores forts, short des faibles. Proxy marché équipondéré, pas les trois facteurs du livre.','Beta instable; neutralité dollar non synonyme de neutralité beta.'),
'Multifactor momentum/low vol':('3.6','Combiner deux sources de signal.','rank(momentum)+rank(-volatilité)','Acheter les meilleurs scores combinés, mensuellement.','Corrélations de facteurs changeantes; facteurs redondants.'),
'Single MA':('3.11','Filtrer les tendances baissières.','P > SMA(100)','Détenir les actifs au-dessus de leur moyenne; sinon liquidités.','Faux signaux en marché latéral.'),
'Two MA':('3.12','Comparer tendance rapide et lente.','SMA(20) > SMA(100)','Long quand la moyenne rapide dépasse la lente; sortie sinon.','Retard et coûts de rotation.'),
'Three MA':('3.13','Filtrer les tendances par trois horizons.','SMA(10)>SMA(30)>SMA(100)','Long seulement si les trois moyennes sont ordonnées.','Filtre tardif; pertes en retournement.'),
'Donchian breakout':('3.15','Capturer une cassure de range.','P[t]>max(P[t-55:t-1])','Entrer au-dessus du plus haut historique; sortir sous le plus bas 20 jours.','Fausses cassures; gaps.'),
'Sector rotation':('4.1','Se placer sur les secteurs les plus forts.','momentum(126), filtre SMA(200)','Classer les ETF sectoriels au-dessus de leur moyenne; acheter le premier quintile.','Univers ETF à fournir, rotation des régimes.'),
'Time-series momentum':('10.4','Suivre la tendance propre à chaque instrument.','sign(P[t]/P[t-126]-1)','Long si rendement positif, short si négatif; normaliser l’exposition brute.','Whipsaws; sur futures le roulement et la marge sont à modéliser.'),
'Inverse volatility':('3.1 / extension','Allouer moins aux actifs les plus volatils.','w_i ∝ 1/std(r_i)','Rééquilibrer tous les 21 jours.','Ignore les corrélations; ne garantit pas des contributions égales au risque.'),
'Dual momentum':('4.1.2','Combiner tendance relative et absolue.','momentum(126)>0 puis classement','Acheter les gagnants positifs, sinon rester cash.','Risque de manquer un rebond rapide.'),
'Mean reversion':('3.9','Rechercher un retour des écarts relatifs à la moyenne.','score_i = -(r_i - mean(r))','Long des retardataires, short des gagnants; signal 5 jours.','Une divergence peut être structurelle.'),
'Pairs trading':('3.8 / variante','Exploiter une divergence temporaire entre deux actifs.','z = (log(A/B)-moyenne)/écart-type','Entrer à |z|>2, sortir au retour vers 0,5; deux premières colonnes.','Corrélation ≠ cointégration; risque short et rupture de relation.'),
'Cluster mean reversion':('3.9.1','Neutraliser des groupes avant de rechercher la réversion.','r_i - moyenne du groupe','Short des surperformants et long des sous-performants du groupe.','Groupes de démonstration arbitraires; fournir classification réelle.'),
'Bollinger reversal':('3.15 / extension','Acheter un écart négatif inhabituel à sa moyenne.','z=(P-SMA20)/std20','Entrée sous -2 écarts-types, sortie au-dessus de -0,5.','Chute durable; non adapté à toutes les tendances.'),
'KNN walk-forward':('3.17','Prédire via situations historiques proches.','moyenne des k=15 rendements futurs des voisins','Features rendements 5/20 jours et vol 20 jours; entraînement roulant 252 jours, prévision 5 jours.','Surapprentissage, non-stationnarité, dépendance des observations.'),
'Volatility targeting':('6.5','Réduire l’exposition quand le risque réalisé augmente.','exposition=min(1,10%/vol annualisée)','Panier égalitaire, ajuster exposition chaque jour.','Risque de gap, volatilité passée non prédictive.'),
'Value':('3.3','Chercher des actions peu chères relativement aux fonds propres.','book value per share / prix','Acheter le quintile supérieur. Données fondamentales disponibles à la date du signal obligatoires.','Value traps et données révisées.'),
'Earnings momentum':('3.2','Exploiter la persistance des surprises de résultats.','SUE=(EPS-EPS année précédente)/std historique','Long des surprises fortes, short des faibles; fournir le SUE publié.','Dates de publication, révisions et gaps.'),
'Implied volatility signal':('3.5','Utiliser l’information issue du marché options.','ΔIV call - ΔIV put','Long/short selon classement; IV observées et comparables requises.','Skew, liquidité et maturités différentes.'),
'Weighted regression':('3.10','Neutraliser des expositions via régression pondérée.','e=r-Xβ; w ∝ -e/variance','Régression transversale, exposition fournie, inversion des résidus.','Matrice mal conditionnée, exposition non stationnaire.'),
'Carry':('8.2 / 9.1','Capturer un différentiel de portage.','score = carry observable annualisé','Long fort carry, short faible; fournir carry et série de rendement total adaptée.','Crash du carry, financement et roll.'),
'Carry momentum':('8.4','Diversifier carry et tendance.','rank(carry)+rank(momentum)','Long/short par score combiné; données de carry requises.','Facteurs peuvent perdre simultanément.'),
}
OPTION_COURSES={
'Long call':('Hausse','Perte limitée à la prime; gain théorique illimité.'),'Long put':('Baisse','Prime à risque; profit limité par un sous-jacent à zéro.'),
'Covered call':('Revenu / hausse modérée','Prime reçue contre hausse plafonnée; baisse du titre non couverte.'),'Protective put':('Couverture','Coût de la prime; plancher de valeur à échéance.'),
'Bull call spread':('Hausse modérée','Débit initial; gains et pertes bornés.'),'Bear put spread':('Baisse modérée','Débit initial; gains et pertes bornés.'),
'Bull put spread':('Stabilité / hausse','Crédit; risque borné par le put acheté.'),'Bear call spread':('Stabilité / baisse','Crédit; risque borné par le call acheté.'),
'Long straddle':('Forte variation','Perte des deux primes si le sous-jacent reste au strike.'),'Long strangle':('Très forte variation','Primes plus faibles, mouvement plus important nécessaire.'),
'Short straddle':('Stabilité','Risque de perte illimitée à la hausse, très importante à la baisse.'),'Short strangle':('Stabilité dans un intervalle','Risque de perte illimitée à la hausse.'),
'Call butterfly':('Stabilité autour du strike central','Gain maximal au centre; perte bornée.'),'Put butterfly':('Stabilité autour du strike central','Gain maximal au centre; perte bornée.'),
'Iron condor (credit)':('Stabilité dans un intervalle','Gain borné au crédit; perte bornée par les ailes.'),'Iron butterfly (credit)':('Stabilité au centre','Crédit maximal si prix final au centre; ailes de protection.'),
'Collar':('Couverture à coût réduit','Plancher par put, plafond par call.'),'Synthetic forward':('Exposition directionnelle','Profil linéaire, risque de baisse comparable à un forward.'),
'Risk reversal':('Hausse / skew','Short put finance le call; risque de baisse significatif.'),'Call ratio backspread':('Forte hausse','Perte intermédiaire; gain illimité à la hausse.'),
'Put ratio backspread':('Forte baisse','Perte intermédiaire; gain borné à la baisse.'),'Box spread':('Financement théorique','Payoff fixe; taux implicite, frais et exercice anticipé critiques.'),
'Strap':('Volatilité avec biais haussier','Deux calls et un put; perte des primes.'),'Strip':('Volatilité avec biais baissier','Un call et deux puts; perte des primes.'),
'Call condor':('Stabilité dans un intervalle','Gain maximal sur un plateau; risque borné.')}

def lesson(name):
    if name in COURSES:
        ref,goal,formula,rules,risk=COURSES[name]
        return f'{name}\n\nOBJECTIF\n{goal}\n\nFORMULE\n{formula}\n\nRÈGLES\n{rules}\n\nRISQUES\n{risk}\n\nEXERCICE\nComparer les résultats hors échantillon et augmenter les coûts de 5 à 25 bps.\n\nSOURCE\n151 Trading Strategies, section {ref}. Implémentation originale / adaptation.'
    if name in OPTION_COURSES:
        from .pricing.payoffs import STRUCTURES
        goal,risk=OPTION_COURSES[name]; legs='\n'.join(f'{qty:+g} {kind}, strike relatif {k:.2f}' for kind,k,qty in STRUCTURES[name])
        return f'{name}\n\nOBJECTIF\n{goal}\n\nJAMBES (spot de référence = 100%)\n{legs}\n\nFORMULE\nPnL = somme des quantités × (payoff - prime).\n\nRISQUES\n{risk}\n\nEXERCICE\nTracer le PnL à échéance; modifier volatilité et maturité. Pas de règle de trading ni backtest options.\n\nSOURCE\n151 Trading Strategies, chapitre 2 / extensions.'
    raise KeyError(name)
