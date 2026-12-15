# Module 19 — Backtester des stratégies d'options (données simulées et données réelles)

> **Objectif** : savoir tester honnêtement une stratégie d'options systématique, lire ses statistiques (rendement, volatilité, drawdown, asymétrie) et comprendre ce que disent les études publiées sur les grands indices de stratégies d'options.
> **Code** : `optionslab/backtest.py` · **Labo** : backtester interactif (marché simulé ou **ton propre fichier CSV**).

---

## 1. Intuition

Une stratégie de vente d'options gagne « souvent un peu » et perd « rarement beaucoup ». Sur trois ans calmes, elle a l'air miraculeuse ; un seul krach peut effacer ces gains. Un backtest sert à voir **toute la distribution** : moyenne, mais surtout queue gauche, drawdown et durée de récupération.

## 2. Ce que disent les données réelles (études publiées)

Cboe calcule depuis 1986 des indices de stratégies sur options du S&P 500 :

| Indice | Stratégie | Ce que montrent les études |
|---|---|---|
| **PUT** | Vente mensuelle de puts ATM garantie par des bons du Trésor | Selon une étude de Bondarenko pour Cboe (2016), le rendement annuel composé depuis mi-1986 était de **10,13 %**, contre **9,85 %** pour le S&P 500, avec une volatilité plus faible |
| **BXM** | Action + vente mensuelle de call ATM (covered call) | Étude Hewitt EnnisKnupp (2012) : de juin 1986 à janvier 2012, 1 $ investi devenait **9,43 $** dans le BXM, contre **9,44 $** dans le S&P 500, avec moins de volatilité |
| **PPUT** | Indice + achat mensuel de put 5 % OTM | La protection coûte : rendement plus faible en marché haussier |

**Pourquoi la vente d'options a-t-elle rapporté ?** Parce que la vol implicite est en moyenne **au-dessus** de la vol réalisée : de 1990 à 2018, le VIX a valu **19,3 %** en moyenne contre **15,1 %** de vol réalisée pour le S&P 500, soit une **prime de risque de volatilité de 4,2 points** (Bondarenko, pour Cboe).

> **Attention** : ces chiffres sont des indices *hypothétiques*, sans frais réels ni impôts, sur une période donnée. La prime existe parce que le vendeur supporte un risque de krach : ce n'est pas un repas gratuit.

## 3. Méthodologie d'un backtest propre

1. **Données** : sous-jacent quotidien + **vol implicite** historique (idéalement la surface entière ; à défaut, VIX/VSTOXX pour l'ATM). Sans vol implicite, on l'approche par la vol réalisée récente + une prime : **c'est une approximation, à signaler**.
2. **Règles écrites avant de regarder le résultat** : strike (ATM, 25Δ, % du spot), échéance, fréquence de roulement, taille, gestion (stop, ajustement).
3. **Pricing réaliste** : smile (les puts OTM sont plus chers), spread bid/ask en vol, frais, marge immobilisée.
4. **Pas de biais** : pas de *look-ahead* (n'utiliser que l'information disponible à la date), pas de *survivorship*, pas de sur-optimisation des paramètres (tester hors échantillon).
5. **Statistiques** : CAGR, volatilité, ratio rendement/risque, **maximum drawdown**, asymétrie (*skewness*), pire jour, temps de récupération, et le P&L par régime de marché.

## 4. Résultats sur marché simulé

Le marché simulé de `simulate_market` combine volatilité stochastique (corrélée négativement au spot), sauts baissiers (krachs) et une vol implicite égale à la vol attendue plus une prime. **Ce sont des données simulées** : elles servent à comprendre les mécanismes, pas à prévoir.

Moyenne sur **20 marchés simulés de 15 ans** (`multi_seed_summary`) :

| Stratégie | CAGR | Volatilité | Rendement / vol | Max drawdown | Asymétrie quotidienne |
|---|---|---|---|---|---|
| Indice seul | 4,9 % | 17,9 % | 0,29 | −51,1 % | −0,33 |
| Put-write (type PUT) | 7,3 % | 11,4 % | 0,68 | −33,3 % | −0,81 |
| Covered call (type BXM) | 7,3 % | 11,4 % | 0,68 | −33,3 % | −0,81 |
| Protective put 95 % (type PPUT) | 3,7 % | 13,2 % | 0,29 | −43,5 % | +0,07 |
| Collar 95/105 | 6,9 % | 9,9 % | 0,70 | −27,2 % | −0,12 |
| Short strangle 90/110 garanti | 3,7 % | 4,9 % | 0,84 | −15,3 % | **−2,37** |

### Lecture

- **Put-write = covered call** (à l'identique ici) : c'est la **parité call-put** ! Action + call vendu = cash + put vendu, même strike, même échéance.
- Vendre des options améliore le rendement par unité de risque **quand la vol implicite est chère**, mais rend la distribution plus asymétrique à gauche.
- Le **short strangle** a le meilleur ratio… et la pire asymétrie (−2,4) : beaucoup de petits gains, quelques grosses pertes. La volatilité seule sous-estime son risque ; regarde le drawdown et l'asymétrie.
- Le **protective put** réduit les pertes extrêmes mais coûte en rendement : c'est une assurance, payée par la prime de risque de vol.

## 5. Tester sur tes données réelles

Prépare un fichier CSV avec au minimum `date,close` (clôtures quotidiennes de l'indice), et si possible une colonne `iv` (vol implicite ATM en %, ex. VSTOXX pour l'Euro Stoxx 50, VIX pour le S&P 500).

```python
from optionslab.backtest import load_csv, run_backtest, metrics
mkt = load_csv("sx5e.csv")                    # colonnes : date, close, iv (facultatif)
for s in ["buy_hold", "putwrite", "collar"]:
    print(s, metrics(run_backtest(mkt, s)["nav"]))
```

Dans la version interactive, le bouton « Charger un CSV » fait la même chose dans le navigateur, sans rien envoyer nulle part.

## 6. Interprétation trading

- Une stratégie de vente de vol se juge sur **le pire scénario survivable**, pas sur la moyenne.
- La **taille** compte plus que le choix du strike : une vente de puts garantie par du cash (pas de levier) survit aux krachs ; la même stratégie avec levier peut être liquidée par les appels de marge (module 18).
- Les fonds d'options combinent souvent vente de vol (portage) et achat de queues (protection) pour lisser le profil.

## 7. Questions d'entretien

1. **Pourquoi un covered call et une vente de put ont-ils le même profil ?** → Parité call-put.
2. **D'où vient le rendement de la vente systématique d'options ?** → La prime de risque de volatilité (vol implicite > vol réalisée en moyenne), qui rémunère le risque de krach.
3. **Quelles statistiques regardes-tu au-delà du Sharpe ?** → Max drawdown, asymétrie, pire jour, durée de récupération, P&L en régime de stress.
4. **Quels biais classiques dans un backtest d'options ?** → Look-ahead, vol implicite approchée, absence de smile et de frais, sur-optimisation, survivorship.

## Sources

- Cboe, « [New Study On Weekly, Monthly S&P 500 PutWrite Indexes Released](https://ir.cboe.com/news/news-details/2016/New-Study-On-Weekly-Monthly-SP-500-PutWrite-Indexes-Released-01-27-2016/default.aspx) » (2016).
- Cboe, « [White Paper Shows Volatility Risk Premium Facilitated Higher Risk-Adjusted Returns for PUT Index](https://www.cboe.com/insights/posts/white-paper-shows-volatility-risk-premium-facilitated-higher-risk-adjusted-returns-for-put-index) ».
- Hewitt EnnisKnupp, « [The CBOE S&P 500 BuyWrite Index (BXM) — A Review of Performance](https://cdn.cboe.com/resources/education/research_publications/HewittEnnisKnupp-BXM-(2012).pdf) » (2012).
- Kakushadze & Serur, *151 Trading Strategies*, §2.2 (covered call), §7 (stratégies de volatilité).
