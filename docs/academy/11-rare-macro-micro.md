# 11 — Stratégies rares : Macro, Micro, Event-Driven et Relative Value

Ce volume est un catalogue de recherche, non une liste de recommandations. Les cas sont hypothétiques et les symboles réels ne désignent que des exemples d'instruments. Aucun cours actuel ni position réelle. Les mécanismes peuvent changer de signe. Les stratégies complexes nécessitent des données et infrastructures spécifiques.

## A. Global Macro : banque centrale, inflation et croissance

### 1. Surprise de taux et forward guidance (Fed, BCE, BoE, BoJ)
Objectif : isoler le repricing inattendu, non la décision brute. Une baisse de 25 bp attendue à 50 bp est une surprise restrictive de +25 bp. Mesurer aussi la variation des taux attendus à différents horizons (SOFR futures/OIS), séparément du communiqué et de la conférence. Instruments de recherche : Treasury 2 ans, SOFR, S&P 500, EUR/USD. Les futures exigent le bon multiplicateur, roll, marge et convention de prix. Risques : anticipation, liquidité, annonces simultanées, erreur de mesure. Le proxy du laboratoire n'est pas le facteur haute fréquence identifié de Gürkaynak, Sack et Swanson.

### 2. Information shock de banque centrale
Objectif : distinguer resserrement pur (taux attendus en hausse, actions en baisse) et nouvelles économiques positives (taux et actions en hausse). Le signe conjoint est une heuristique ex post, pas une identification structurelle. Utiliser un indice large indépendant de l'action étudiée pour éviter une régression tautologique. Exemple : baisse des taux et baisse des actions peut traduire des perspectives de croissance dégradées. Tester les rendements après la fenêtre d'identification, jamais dans cette même fenêtre. Voir Jarociński et Karadi (2020).

### 3. Pre-FOMC drift
Objectif : étudier si une prime existe avant une réunion programmée, sans connaître son résultat. Comparer les fenêtres préannonce de réunions connues à l'avance à des jours témoins de même heure et calendrier. Le travail de Lucca et Moench a documenté ce phénomène sur une période historique; Kurov et al. ont observé son affaiblissement/disparition dans une période ultérieure. Aucun signal permanent supposé; tester séparément chaque régime, coûts et surprises. Instruments : futures indice, ETF large.

### 4. CPI / NFP surprise cross-asset
Comparer première publication et consensus horodaté avant annonce. Inflation supérieure aux attentes peut accroître taux réels/anticipés, peser sur actifs de duration longue et modifier USD; emploi fort peut soutenir bénéfices ou repousser l'assouplissement. Score z=(publié-consensus)/écart-type historique des erreurs connu avant événement. Ne pas utiliser données révisées ni consensus reconstruits après coup. Instruments : Treasury, indice actions, FX, options. Risques : stagflation, composantes contradictoires, spreads et latence.

### 5. DV01-neutral curve steepener/flattener
Isoler la pente entre deux maturités : slope=y10-y2. Un steepener peut être bull (2 ans baisse davantage) ou bear (10 ans monte davantage). Pour une exposition à hausse de pente, long duration courte et short duration longue, avec DV01 absolus appariés; P&L approximatif D*(Δy10-Δy2) si changements en bp. Exemple : 100 USD/bp sur chaque jambe et +12 bp de pente = +1200 USD avant frais et convexité. Instruments : futures Treasury ou swaps. Risques : CTD, conversion factor, basis, convexité, financement.

### 6. Inflation breakeven relative value
Comparer nominal et TIPS de maturité comparable : breakeven ≈ nominal - réel. Long TIPS et short nominal DV01-apparié pour exposition à élargissement du breakeven. Exemple 4,2%-1,8%=2,4%; ce n'est pas une prévision pure du CPI, car primes de risque et liquidité. Risques : indexation, saisonnalité, liquidité, convexité, fiscalité.

### 7. FX cross-currency basis
Comparer forward FX observé au forward de parité couverte calculé avec taux de financement cohérents. Pour spot en USD/EUR, F*=S exp((rUSD-rEUR)T). L'écart annualisé log(F/F*)/T est un proxy, non la convention contractuelle d'une basis swap. Écart peut refléter financement USD, bilan bancaire et collateral. Instruments : FX swaps, forwards. Risques : bilan, crédit, bid/ask, cross-currency collateral; pas d'arbitrage garanti. Du, Tepper, Verdelhan.

### 8. Commodity calendar spreads
Étudier pente de courbe (backwardation/contango), stocks, capacité de stockage et saisonnalité. Spread Fnear-Ffar, en unités de prix. Exemple hypothétique pétrole proche 80, lointain 76 : +4 de spread; acheter proche/vendre loin expose au changement de spread, non à la seule hausse du pétrole. Contrats, livraison, roll et marge indispensables. Ne pas confondre prix spot et rendement de futures.

## B. Microéconomie d'entreprise et equity event-driven

### 9. Post-earnings announcement drift (PEAD)
Objectif : tester une assimilation progressive des surprises de bénéfices. Score SUE=(EPS publié-EPS consensus)/dispersion historique des erreurs; utiliser date/heure réelle, version du consensus et nature GAAP/ajustée comparable. Exemple fictif : EPS 1,20 vs 1,00, dispersion 0,10 => +2. Comparer rendement futur excédentaire, après annonce et exécution. Risques : guidance opposée, révisions, petites capitalisations illiquides, coûts.

### 10. Earnings quality / accruals
Étudier différence entre bénéfice et cash-flow opérationnel : (résultat net-CFO)/actifs moyens. Un ratio élevé peut signaler une faible conversion cash, mais aussi une phase de croissance ou saisonnalité. Comparer au secteur et aux périodes antérieures, avec données publiées. Exemple 120 de résultat, CFO 70, actifs moyens 1000 : 5%. Pas une preuve de fraude. Instruments : actions/portefeuille long-short sectoriel; contrôler borrow et exposition aux facteurs.

### 11. Supplier-customer lead-lag
Hypothèse : une nouvelle chez un client important peut se transmettre à son fournisseur avec délai. Exemple de recherche : demande de serveurs IA annoncée par un acheteur, puis exposition d'un fabricant de composants; vérifier les relations et parts de revenus au moment considéré. Score = surprise client × exposition fournisseur, connue avant signal. Contrôler facteur secteur, annonce propre au fournisseur, liens devenus obsolètes et fuite de données. Le code calcule un score conditionnel, pas un modèle de supply chain complet.

### 12. Buyback versus dilution
Comparer actions réellement rachetées, émissions et dilution liée aux rémunérations. Score indicatif=(rachats cash-émissions cash)/capitalisation avant publication; rapprocher variation du nombre dilué d'actions. Programme annoncé ≠ exécuté. Une entreprise qui rachète avec dette peut augmenter risque en période de taux élevés. Étudier retour ajusté secteur et facteurs; ne pas confondre financement et amélioration opérationnelle.

### 13. Merger arbitrage
Objectif : analyser le spread d'une acquisition annoncée. Cas cash fictif : offre 110, cours cible 104, prix de rupture hypothétique 80. Espérance simplifiée p×110+(1-p)×80; seuil de rentabilité hors actualisation et frais p=(104-80)/(110-80)=80%. Risques : antitrust, financement, calendrier, rupture, autres offres. Pas d'annualisation naïve ni probabilité implicite unique si prix de rupture incertain. Cas action contre action nécessite ratio, short acquéreur et dividendes.

### 14. Spin-off / forced selling
Hypothèse : cession mécanique de titres distribués par des investisseurs non autorisés à conserver la filiale. Étudier flux et prix autour de la distribution, index eligibility, taille, float, bilan pro forma. Long/short relatif ou étude événementielle; distinguer pression temporaire et faiblesse fondamentale. Risques : données rares, restructuration, dette transférée, illiquidité.

### 15. Equity duration / refinancing sensitivity
Comparer sociétés dont les flux sont lointains ou dont la dette doit être refinancée. DCF simplifié avec chocs du taux d'actualisation; choc de taux d'intérêt sur dette flottante ou arrivant à échéance, sans double comptage. Exemple 100 de cash-flow dans 10 ans : valeur 46,32 à 8%, 38,55 à 10% (capitalisation annuelle). Un éditeur logiciel et une banque n'ont pas la même transmission; la banque dépend aussi marge nette d'intérêt, dépôts, couverture, crédit. La duration d'une action n'est pas constante.

## C. Relative value, volatilité et microstructure

### 16. Dispersion / correlation trading
La variance d'indice dépend des variances individuelles et des covariances. Comparer variance implicite indice et panier de composants avec poids et strikes cohérents. Long variance composants / short variance indice peut exposer à une baisse de corrélation, mais porte également vol, skew et rebalancement. Événements micro (earnings) versus chocs macro communs (FOMC). Le proxy de corrélation moyenne du code suppose même corrélation entre toutes les paires; ce n'est pas un contrat exécutable.

### 17. Variance risk premium / event volatility
Comparer variance implicite (mesure risque-neutre) et prévision de variance réalisée sur même horizon. Score=IV²-prévision de variance. Une IV de 30% et prévision 25% donnent 0,0275 de variance annualisée. Pas de vente automatique de volatilité : saut, convexité et marge. Autour earnings/FOMC, comparer prime à mouvements attendus en modélisant l'événement et les échéances. Une IV crush n'implique pas que le vendeur gagne si le spot saute.

### 18. Convertible arbitrage
Combiner convertible et couverture delta de l'action; rechercher une anomalie de valorisation du mélange dette + option de conversion. Ajuster taux, spread de crédit, borrow, dividendes, clauses de call et conversion, gamma et liquidité. En stress crédit, le hedge equity seul ne protège pas. Cas théorique : delta 0,4 par action équivalente, short 40 actions pour 100 unités équivalentes. Pas de pricer convertible complet ici.

### 19. Index rebalance / inclusion
Hypothèse : fonds indiciels réallouent autour d'un changement d'indice annoncé. Distinguer annonce et date effective; mesurer volume, turnover, float et impact; examiner réversion post-événement. Aucun usage de composition future non connue. Risques : arbitrage concurrentiel, prix déjà anticipé, clôture difficile à reproduire.

### 20. Order-flow imbalance / market making
Score (volume acheteur-volume vendeur)/(somme), ou imbalance du carnet selon définition. Étudier prédiction de rendement futur après latence, pas variation contemporaine; quotes et trades horodatés. Combiner Hawkes (activité) et contrôle d'inventaire (risque). Un événement Fed élargit souvent l'incertitude d'exécution; suspendre les simulations qui supposent des spreads fixes irréalistes. Risques : adverse selection, priorité de file, annulations, classification des trades. Pas de HFT réel.

## D. Transmission macro → entreprise → prix

```mermaid
flowchart TD
    A["Fed / BCE / inflation / emploi"] --> B["Surprise vs anticipations"]
    B --> C["Taux réels / courbe / USD / spreads"]
    C --> D["Actualisation et financement"]
    C --> E["Demande / coût des intrants / change"]
    F["Bénéfices / guidance / bilan / concurrence"] --> E
    D --> G["Valorisation"]
    E --> G
    G --> H["Signal relatif ou événementiel"]
    H --> I["Test après disponibilité / coûts / risque"]
```

| Exemple d'actif (pas de cotations actuelles) | Variables macro | Variables micro | Hypothèse à falsifier |
|---|---|---|---|
| NVDA | Taux réels, USD, cycle capex | Demande GPU, marges, concurrence, restrictions export | Distinguer duration et révisions bénéficiaires |
| JPM | Pente, taux courts, crédit | Dépôts, marge nette, provisions, capital | Une pente plus forte ne suffit pas à prévoir le bénéfice |
| XOM | Pétrole, USD, croissance | Production, coûts, capex, raffinage | Sensibilité au brut dépend du mix d'activité |
| ETF immobilier | Taux réels, spreads | Dette, maturités, occupation, loyers | Risque de refinancement versus évolution loyers |
| Treasury / SOFR | Inflation, emploi, guidance | Convention du contrat / liquidité | Surprise de trajectoire et pente |
| EUR/USD | Différentiel Fed/BCE, risque global | Funding et flux | Distinguer carry, basis et direction |

## Sources et lecture

- [FOMC calendrier, communiqués, projections](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) ; [BLS calendrier des publications](https://www.bls.gov/schedule/) ; [SEC EDGAR API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).
- Gürkaynak, Sack, Swanson, [Do Actions Speak Louder Than Words?](https://www.federalreserve.gov/econres/feds/do-actions-speak-louder-than-words-the-response-of-asset-prices-to-monetary-policy-actions-and-statements.htm).
- Jarociński et Karadi, [Deconstructing Monetary Policy Surprises](https://doi.org/10.1257/mac.20180090).
- Lucca et Moench, [Pre-FOMC announcement drift](https://www.newyorkfed.org/research/staff_reports/sr512.html); Kurov, Wolfe, Gilbert, [The disappearing pre-FOMC announcement drift](https://pubmed.ncbi.nlm.nih.gov/33013237/).
- Du, Tepper, Verdelhan, [Deviations from Covered Interest Rate Parity](https://www.nber.org/papers/w23170).
- PEAD : Bernard et Thomas (1989, 1990), références classiques; [étude complémentaire 2024](https://www.sciencedirect.com/science/article/pii/S1057521924003922).
- Les autres fiches décrivent des mécanismes et hypothèses pédagogiques, non une revue exhaustive de leur littérature.

[Laboratoire événementiel](12-event-lab.md) · [Sommaire](README.md)
