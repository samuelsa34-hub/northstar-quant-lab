# Module 18 — Les options listées en pratique : Eurex, ordres, échéances, marges

> **Objectif** : savoir comment une option se traite, se compense, s'exerce et se margine sur un marché organisé (Eurex en exemple), et faire les calculs qu'un sales trader fait chaque jour.
> **Code** : `optionslab/margin.py` · **Labo** : calculateur de marge SPAN et ticket d'ordre combo.

---

## 1. Intuition

Le modèle de Black-Scholes ne dit rien de la vie réelle d'un contrat : quotité, pas de cotation, heure du fixing, qui exerce, combien de collatéral déposer. Sur un desk de dérivés listés, ces détails font la différence entre un ordre bien exécuté et une erreur coûteuse.

## 2. Lire une fiche de contrat : l'option sur Euro Stoxx 50 (OESX)

| Caractéristique | OESX | Ce que ça implique |
|---|---|---|
| Sous-jacent | Indice EURO STOXX 50 | Pas de livraison possible : règlement en cash |
| Valeur du contrat | **10 € par point d'indice** | Une prime de 101,0 points = 1 010 € par contrat |
| Pas de cotation | 0,1 point = 1 € | Le spread minimum coûte 1 € par contrat |
| Style | Européen | Pas d'exercice anticipé |
| Échéance standard | 3e vendredi du mois | Les échéances trimestrielles concentrent l'open interest |
| Prix de règlement final | **Moyenne de l'indice entre 11h50 et 12h00 CET** le jour d'échéance | Le payoff ne dépend pas du cours de clôture : un « mini-asiatique » de 10 minutes |
| Prix de règlement quotidien | Fixé par Eurex avec le modèle de Black-76 (dividendes et taux pris en compte) | C'est ce prix qui sert aux marges quotidiennes |
| Intervalles de strikes | 25 points jusqu'à 6 mois, 50 points ensuite, 100 au-delà de 3 ans | Les strikes « ronds » concentrent le pin risk |

Autres familles à connaître :

| Famille | Exemple | Particularité |
|---|---|---|
| Options sur actions | Eurex, Euronext (100 actions en général) | **Américaines**, règlement physique : exercice = livraison d'actions |
| Options sur futures de taux | Options sur Euro-Bund (OGBL) | Américaines ; l'exercice crée une **position en future** ; prime réglée **« futures-style »** (module 20) |
| Options sur futures de taux courts | Euribor 3M, SOFR 3M | Prix du future = 100 − taux : un call sur le future est un floor sur le taux |
| Options sur indice US | SPX (Cboe) | Européennes, cash, quotité 100 $ par point |

**Exemple de calcul** (Euro Stoxx 50 à 5 000, put 4 800 à 3 mois, vol 20 %, taux 2,5 %) : prime = **101,02 points** = 1 010,20 € par contrat. Pour 10 contrats : 10 102 €. Delta du put ≈ −0,30 → équivalent à −0,3013 × 10 contrats × 10 € × 5 000 = **−150 640 € d'exposition indice**.

## 3. Le cycle de vie d'un ordre

```
Client ──► Sales trader ──► Exécution ──────────────► Chambre de compensation (Eurex Clearing)
           (prise d'ordre,   - carnet électronique       - devient contrepartie centrale
            prix en vol      - ordre combo (stratégie)   - appelle marge initiale + variation
            ou en points)    - bloc négocié (TES/EnLight)
```

- **Ordre simple** : acheter 50 OESX déc. 4 800 put à 101,0.
- **Ordre combo / stratégie** : la plateforme permet de traiter une stratégie entière (spread, straddle, risk reversal, butterfly) **en un seul prix net**, sans risque de jambe (*legging risk*) : on ne se retrouve jamais avec une seule jambe exécutée.
- **Combo avec delta (« delta-neutral », « vs future »)** : on traite l'option et sa couverture en future dans le même ordre. Le prix est convenu avec une **référence de future** (le *ref*) ; le delta échangé est fixé à l'avance. C'est la manière normale de coter de la vol entre professionnels.
- **Blocs** : les gros volumes se négocient hors carnet puis sont enregistrés à la chambre (services de *block trade*, avec une taille minimale par produit).

### Coter en vol plutôt qu'en prix

Un market maker répond « 20,2 / 20,8 » (vol). Le prix en points s'en déduit avec la référence de future et le modèle de la chambre. Avantage : la cotation ne bouge pas à chaque tick du future.

**Spread en vol → spread en euros** : spread de 0,6 point de vol × vega. Put 4 800 3 mois : vega ≈ 8,7 points d'indice par point de vol → 0,6 × 8,7 = 5,2 points = **52 € par contrat**. C'est le coût d'aller-retour à payer par l'investisseur.

## 4. Open interest, volume et indicateurs

| Indicateur | Définition | Lecture |
|---|---|---|
| Volume | Contrats échangés dans la journée | Activité |
| Open interest (OI) | Contrats encore ouverts | Positions en place ; un OI élevé sur un strike = aimant à l'échéance |
| Put/call ratio | Volume (ou OI) puts / calls | > 1 : demande de protection ; indicateur contrarien souvent cité |
| Max pain | Strike où la valeur totale des options détenues est minimale | Théorie (contestée) d'attraction du spot à l'échéance |
| Gamma des market makers (GEX) | Gamma agrégé estimé des teneurs de marché | Short gamma agrégé → mouvements amplifiés ; long gamma → marché « collé » |

## 5. Exercice, assignation, échéance

| Situation | Ce qui se passe |
|---|---|
| Option sur indice européenne ITM à l'échéance | Exercice automatique, flux cash = (prix final − K) × 10 € |
| Option sur action américaine | Le détenteur peut exercer chaque jour ; la chambre **assigne au hasard** un vendeur |
| Exercice d'une option sur future | Création d'une position future au prix d'exercice |
| Option à la monnaie à l'échéance | Pin risk : incertitude sur l'exercice (module 11, cas 1) |
| Veille de dividende (action américaine) | Les calls ITM à faible valeur temps sont exercés pour capter le dividende (module 22) |

**Piège classique** : le prix final de l'OESX est la moyenne 11h50-12h00. Un trader qui couvre son delta à la clôture de 17h30 a déjà un résultat fixé à midi : entre 12h00 et 17h30, sa couverture « tourne dans le vide ».

## 6. Les marges

Le vendeur d'options dépose une **marge initiale** (couverture des pertes potentielles pendant la liquidation en cas de défaut) ; chaque jour, la **marge de variation** règle les gains et pertes.

### 6.1 L'approche SPAN (16 scénarios)

On revalorise le portefeuille sous 16 scénarios : variation du sous-jacent de 0, ±1/3, ±2/3, ±3/3 de l'**intervalle de balayage** (*scan range*), chacun avec vol en hausse et en baisse ; plus deux mouvements extrêmes (±2 × scan) dont on ne retient qu'une fraction (35 %). Marge ≈ pire perte.

**Exemple** (`span_scenarios`) : vente de 10 puts OESX 4 800 (scan 12 %, vol ±4 points) :

| Scénario | P&L |
|---|---|
| Indice −12 %, vol +4 | **−35 119 €** (pire cas = marge) |
| Indice −8 %, vol +4 | −21 835 € |
| Indice +12 %, vol −4 | +9 756 € |
| Indice −24 % (extrême, retenu à 35 %) | −30 476 € |

Si on achète en plus 10 puts 4 500 (put spread), la marge tombe à **14 042 €** : la jambe achetée limite la perte maximale.

### 6.2 L'approche portefeuille d'Eurex : Prisma

Eurex Clearing marge par **portefeuille**. Les produits aux caractéristiques de risque proches sont regroupés en *liquidation groups*, chacun avec sa durée de liquidation (*margin period of risk*). Le risque de marché combine une **simulation historique filtrée** (rendements passés renormalisés par la vol actuelle, modèle EWMA) et des scénarios de **période de stress**, qui servent de plancher quand la volatilité courante est faible. S'y ajoutent des composantes de liquidité et d'erreur de modèle. Prisma reconnaît les compensations entre produits listés, OTC et obligations, ce qui réduit la marge des portefeuilles couverts.

Version pédagogique dans `fhs_margin` : ES à 99 % des P&L revalorisés sur les rendements filtrés, plancher de stress.

### 6.3 Ce qu'il faut retenir pour un client

- Vendre des options **nues** coûte cher en marge et la marge **augmente quand le marché baisse** (la vol monte) : c'est procyclique, d'où les ventes forcées en krach.
- Les **spreads** et les positions couvertes réduisent fortement la marge.
- Une option achetée ne demande pas de marge au-delà de la prime (sauf options futures-style, où la prime elle-même est margée).

## 7. Interprétation trading

- Coter en vol avec référence future, traiter les stratégies en combo, surveiller l'OI par strike avant l'échéance.
- Une bonne idée de trade peut être tuée par la **liquidité** (spread en vol × vega) ou par la **marge** (rendement sur capital immobilisé).

## 8. En Python

```python
from optionslab.margin import span_scenarios, fhs_margin
pos = [{"kind": "put", "qty": -10, "K": 4800, "T": 0.25, "sigma": 0.20, "mult": 10}]
print(span_scenarios(pos, 5000, 0.025)["scan_risk"])        # ≈ 35 119 €
```

## 9. Questions d'entretien

1. **Que vaut un contrat OESX coté 101 ?** → 1 010 € (10 € par point).
2. **Pourquoi traiter un straddle en combo ?** → Un prix net unique, pas de risque de jambe.
3. **Qu'est-ce qu'un trade « delta-neutral vs future » ?** → Option + couverture en future dans le même ordre, avec une référence de prix.
4. **Pourquoi les marges augmentent-elles en krach ?** → Les scénarios reposent sur la vol récente (filtrage) ou des chocs de vol : la vol monte, la marge aussi.
5. **Comment le prix final de l'OESX est-il calculé ?** → Moyenne de l'indice entre 11h50 et 12h00 CET le jour d'échéance.
6. **Différence entre volume et open interest ?** → Flux du jour vs stock de positions ouvertes.

## Sources

- Eurex, fiches produit [EURO STOXX 50 Index Options (OESX)](https://www.eurex.com/ex-en/markets/idx/stx/euro-stoxx-50-derivatives/products/EURO-STOXX-50-Index-Options-46548) et [Options on Euro-Bund Futures](https://www.eurex.com/ex-en/markets/int/long-term-interest-rates/fix-opt/government-bonds/Options-on-Euro-Bund-Futures-137308).
- Eurex Clearing, [Prisma factsheet](https://www.eurex.com:443/resource/blob/32810/5b952ae80d951499225f62175be8f992/data/factsheet_eurex_clearing_prisma.pdf) et [brochure Prisma](https://www.eurex.com/resource/blob/32818/f036c5e7dd72a249c9926f15ff413b65/data/brochure_eurex-clearing-prisma.pdf).
- Hull, ch. 10 (marchés d'options, marges).
