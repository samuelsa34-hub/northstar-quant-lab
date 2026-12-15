# Module 21 — Options de change : deltas, cotations RR/BF, vanna-volga

> **Objectif** : parler la langue du desk FX : passer d'une cotation en deltas et en vols (ATM, 25Δ RR, 25Δ BF) à des strikes et des prix, choisir la bonne convention de delta, et pricer n'importe quel strike par la méthode vanna-volga.
> **Code** : `optionslab/fx.py` · **Labo** : du triplet ATM/RR/BF au smile et aux prix.

---

## 1. Intuition

En change, un client demande « le 25-delta put EUR 3 mois » et non « le put 1,05 ». Le desk répond en vol. Pourquoi ? Parce que le delta est comparable d'une paire à l'autre et d'une maturité à l'autre, et que la vol varie moins que le prix.

Paire FOR/DOM, par exemple EURUSD : EUR étranger, USD domestique, spot en USD par EUR. Garman-Kohlhagen (module 05) : $q = r_f$.

## 2. Les conventions de delta

| Convention | Formule (call) | Quand |
|---|---|---|
| Delta spot | $e^{-r_fT}N(d_1)$ | Couverture en spot, maturités courtes |
| Delta forward | $N(d_1)$ | Couverture en forward, maturités > 1 an |
| Delta spot **ajusté de la prime** | $e^{-r_fT}\frac{K}{F}N(d_2)$ | Prime payée en devise étrangère (ex. USDJPY, prime en USD) |

**Pourquoi ajuster de la prime ?** Si la prime est payée dans la devise du sous-jacent, l'acheteur a déjà une exposition (négative) à cette devise : il doit couvrir moins.

**Exemple** (EURUSD 1,08, 6 mois, $r_{USD}$ 4,5 %, $r_{EUR}$ 2,5 %) :

| Pivot | Vol | Strike (delta spot) | Strike (delta forward) | Strike (spot, prime ajustée) |
|---|---|---|---|---|
| Put 25Δ | 8,95 % | 1,04802 | 1,04737 | 1,04605 |
| Call 25Δ | 7,75 % | 1,13302 | 1,13363 | 1,13139 |

Un écart de 2 pips sur le strike change le prix : **toujours confirmer la convention** avec la contrepartie.

## 3. L'ATM « delta-neutral straddle »

L'ATM du marché FX est le strike où call et put ont des deltas opposés : un straddle sans delta.
$$K_{ATM} = F\,e^{+\sigma^2T/2} \text{ (sans ajustement)},\qquad K_{ATM} = F\,e^{-\sigma^2T/2} \text{ (prime ajustée)}$$
Exemple : forward 1,09085, vol 8 % → $K_{ATM}$ = **1,0926** (1,08911 avec ajustement de prime).

## 4. Les cotations : risk reversal et butterfly

$$RR_{25} = \sigma_{C25} - \sigma_{P25},\qquad BF_{25} = \frac{\sigma_{C25} + \sigma_{P25}}{2} - \sigma_{ATM}$$

Donc : $\sigma_{C25} = \sigma_{ATM} + BF + RR/2$ et $\sigma_{P25} = \sigma_{ATM} + BF - RR/2$.

Exemple : ATM 8,00 %, RR −1,20 %, BF 0,35 % → put 25Δ **8,95 %**, call 25Δ **7,75 %** : le marché paie plus cher la protection contre la baisse de l'EUR.

> Nuance de pro : le BF coté est en réalité un « market strangle » (prix d'un strangle à une vol unique), différent du « smile strangle » ci-dessus. L'écart est faible quand le RR est petit ; les desks le corrigent par une calibration supplémentaire.

**Lecture** : RR < 0 → puts de la devise étrangère plus chers (peur de sa baisse) ; BF élevé → queues épaisses (événement, élection).

## 5. Vanna-volga : pricer n'importe quel strike

Le marché ne donne que 3 vols (25P, ATM, 25C). Pour un strike quelconque, la méthode vanna-volga (Castagna-Mercurio) part du prix Black-Scholes à la vol ATM et ajoute **le coût de couverture** des trois risques que BS ignore : vega, vanna, volga. On trouve trois poids $x_1, x_2, x_3$ sur les options pivots qui répliquent ces sensibilités :

$$C_{VV}(K) = C_{BS}(K, \sigma_{ATM}) + \sum_{i=1}^{3} x_i(K)\left[C_{mkt}(K_i) - C_{BS}(K_i, \sigma_{ATM})\right]$$

Propriété : reprise exacte des trois pivots (vérifiée dans les tests). Exemple de smile obtenu :

| Strike | 1,02 | 1,05 | 1,10 | 1,14 |
|---|---|---|---|---|
| Vol vanna-volga | 9,76 % | 8,90 % | 7,91 % | 7,76 % |

**Usage** : pricer les strikes cassés et les barrières FX (avec des ajustements pour la probabilité de survie), interpoler le smile entre pivots.

## 6. Grecques spécifiques au FX

- **Deux rhos** : sensibilité au taux domestique et au taux étranger.
- **Delta en devise** : un delta de 0,25 sur 10 M€ de nominal = 2,5 M€ à vendre en spot.
- **Le vega se cote par tenor** (1W, 1M, 3M, 1Y) et les RR/BF se couvrent avec des RR/BF.

## 7. Questions d'entretien

1. **Qu'est-ce qu'un 25-delta risk reversal ?** → Long call 25Δ / short put 25Δ ; sa cote en vol mesure le skew.
2. **Pourquoi l'ATM FX n'est-il pas le forward ?** → Convention delta-neutral straddle : $K = F e^{\sigma^2T/2}$.
3. **Quand utilise-t-on le delta ajusté de la prime ?** → Quand la prime est payée dans la devise étrangère.
4. **Que fait la méthode vanna-volga ?** → Elle ajoute au prix BS le coût de couverture du vega, de la vanna et de la volga avec 3 options liquides.
5. **RR = −1,5 sur EURUSD : lecture ?** → Les puts EUR coûtent 1,5 point de vol de plus que les calls EUR : le marché craint une baisse de l'euro.

## Pour aller plus loin

- Hull, ch. 17 (options sur devises).
- Castagna & Mercurio, « The vanna-volga method for implied volatilities », *Risk* (2007).
- Bouzoubaa & Osseiran, ch. 7.4 (quantos et risques de change).
