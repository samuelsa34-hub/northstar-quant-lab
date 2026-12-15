# Module 24 — Sujets avancés : convertibles, attribution du skew, SLV, vanna-volga sur un book, CVA

> **Objectif** : aller au niveau d'un desk d'exotiques ou d'un quant : pricer une obligation convertible, savoir comment le P&L dépend de la dynamique du smile, comprendre la vol stochastique locale, neutraliser vega-vanna-volga d'un book et intégrer le risque de contrepartie.
> **Code** : `optionslab/advanced.py` · **Labo** : convertible, attribution du skew, CVA.

---

## 1. Obligations convertibles

### Intuition
Une convertible est une obligation que le porteur peut échanger contre un nombre fixé d'actions (le **ratio de conversion**). Valeur ≈ obligation + call sur l'action, mais le call est payé en renonçant au remboursement, et le tout dépend du **risque de crédit** de l'émetteur.

### Vocabulaire
| Terme | Définition |
|---|---|
| Parité | Ratio × cours de l'action : valeur de conversion immédiate |
| Plancher obligataire (*bond floor*) | Valeur de l'obligation seule, actualisée au taux + spread de crédit |
| Prime de conversion | Prix / parité − 1 |
| Delta | Sensibilité du prix au cours de l'action (en nombre d'actions par obligation) |
| Call émetteur / put porteur | Clauses de remboursement anticipé |

### Modèle de Tsiveriotis-Fernandes (1998)
On sépare la valeur en une **composante action** (actualisée au taux sans risque, car elle sera payée en actions) et une **composante dette** (actualisée au taux sans risque + spread de crédit). À chaque nœud d'un arbre : conversion si la parité dépasse la valeur de détention.

Exemple (`convertible_tf` : action 100, ratio 1, nominal 100, coupon 1 %, 5 ans, vol 30 %, spread 3 %) :

| Cas | Prix | Delta | Plancher | Parité | Prime de conversion |
|---|---|---|---|---|---|
| Action à 100 | **115,84** | 0,78 | 78,40 | 100 | 15,8 % |
| Action à 60 | **89,47** | 0,50 | 78,40 | 60 | 49,1 % |

**Lecture** : quand l'action baisse, la convertible se rapproche de son plancher obligataire (profil défensif) ; quand elle monte, elle suit l'action (delta → 1).

### L'arbitrage de convertibles
Un fonds achète la convertible et vend $\Delta$ actions : il est **long gamma et long vega** sur l'action pour un coût souvent inférieur à celui des options listées, mais **long crédit** (perd si le spread de l'émetteur s'écarte) et exposé à la liquidité.

## 2. Attribution du P&L et dynamique du smile

Quand le spot bouge, de combien bouge la vol d'**un strike donné** ? Cela dépend du régime (module 07) :

Exemple : call strike 100, 3 mois, vol ATM 20 %, skew 0,15 par unité de log-moneyness ; le spot passe de 100 à 95 en un jour.

| Régime | Vol du strike 100 après | P&L | Dont delta-gamma | Dont vega « du smile » |
|---|---|---|---|---|
| Sticky strike | 20,00 % | −2,27 | −2,25 | 0 |
| Sticky moneyness | 19,23 % | −2,40 | −2,25 | −0,15 |

En sticky moneyness, le strike 100 devient « plus OTM » relativement au nouveau spot, donc sa vol baisse le long du skew : P&L supplémentaire négatif pour un long call. **Un trader qui ne connaît pas le régime de son marché ne comprend pas son P&L.** Les desks mesurent le régime empiriquement (régression de la variation de vol ATM sur le rendement du spot).

## 3. Vol stochastique locale (SLV)

- La **vol locale** (Dupire) reprice toutes les vanilles mais donne une dynamique de smile irréaliste.
- La **vol stochastique** (Heston) a une bonne dynamique mais ne reprice pas toutes les vanilles.
- La **SLV** combine les deux : $dS/S = L(S,t)\sqrt{v_t}\,dW$, où la **fonction de levier** $L$ est choisie pour reproduire exactement les vanilles :
$$L(S,t)^2\,\mathbb{E}[v_t \mid S_t = S] = \sigma_{loc}(S,t)^2$$
- Calibration par **méthode des particules** : simulation de trajectoires, estimation de $\mathbb{E}[v \mid S]$ par classes de spot, mise à jour de $L$ pas à pas (`slv_leverage`).
- Un paramètre de **mélange** (part de vol stochastique) se calibre sur les exotiques liquides (barrières, cliquets). C'est le modèle standard des desks equity et FX pour les produits dépendants du chemin.

## 4. Vanna-volga appliqué à un book

Un book d'exotiques a du vega, de la vanna et de la volga. Avec trois options liquides (put 25Δ, ATM, call 25Δ), on résout un système 3 × 3 pour neutraliser les trois à la fois (`vv_hedge_weights`). Ensuite, le delta se neutralise avec le sous-jacent. C'est la version « couverture » de la méthode de pricing du module 21.

## 5. CVA : le risque que ta contrepartie fasse défaut

Si tu **achètes** une option OTC, tu es exposé : si la contrepartie fait défaut quand l'option vaut beaucoup, tu ne seras pas payé.
$$\text{CVA} = (1 - R)\sum_i EE(t_i)\,DF(t_i)\,PD(t_{i-1}, t_i)$$

| Terme | Sens |
|---|---|
| $R$ | Taux de recouvrement (souvent 40 %) |
| $EE(t)$ | Exposition attendue en $t$ (valeur moyenne positive de la position) |
| $PD$ | Probabilité de défaut sur l'intervalle (intensité $h$ : $e^{-ht_{i-1}} - e^{-ht_i}$) |

Exemple : call 1 an ATM acheté (9,41), intensité de défaut 3 %/an, recouvrement 40 % → CVA ≈ **0,17**, soit 1,8 % du prix.

**Raccourci utile** : pour une option achetée (valeur toujours positive), l'exposition attendue actualisée est constante et égale au prix d'aujourd'hui (la valeur actualisée est une martingale sous $\mathbb{Q}$). Donc $\text{CVA} = (1-R)\,V_0\,(1 - e^{-hT})$ = 0,6 × 9,41 × (1 − e^{−0,03}) = **0,167**, ce que confirme la simulation. Le prix « juste » = prix sans risque − CVA. Collatéral (CSA) et compensation centrale réduisent fortement ce risque : c'est une des raisons de la migration vers les marchés listés.

## 6. Questions d'entretien

1. **Qu'est-ce que le plancher obligataire d'une convertible ?** → La valeur de l'obligation seule, actualisée avec le spread de crédit.
2. **Que gagne un fonds d'arbitrage de convertibles ?** → La convexité (gamma) bon marché et la vol, contre un risque de crédit et de liquidité.
3. **Sticky strike ou sticky delta : quel impact sur ton P&L ?** → Section 2.
4. **Pourquoi la SLV ?** → Reprice les vanilles (vol locale) avec une dynamique de smile réaliste (vol stochastique).
5. **Qu'est-ce que la CVA ?** → L'ajustement de prix pour le risque de défaut de la contrepartie.

## Pour aller plus loin

- Hull, ch. 27 (modèles et méthodes numériques avancés, dont les convertibles), ch. 24 (risque de crédit).
- Bouzoubaa & Osseiran, ch. 4.3 et 9.4 (modèles de vol, smile dynamics).
- Tsiveriotis & Fernandes, « Valuing convertible bonds with credit risk », *Journal of Fixed Income* (1998).
