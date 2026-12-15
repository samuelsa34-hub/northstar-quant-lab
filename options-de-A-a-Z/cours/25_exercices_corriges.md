# Module 25 — Exercices corrigés progressifs (mode entraînement)

> **Méthode** : fais les exercices **un par un**. Écris ta réponse, puis lis **l'indice** si tu bloques, et seulement ensuite **la solution** (en fin de module). Dans la version interactive, l'entraîneur pose une question à la fois, avec des chiffres tirés au hasard, vérifie ta réponse, donne un indice au premier essai faux et la solution détaillée ensuite.
> Niveaux : ★ fondamentaux · ★★ pricing et grecques · ★★★ trading et desk · ★★★★ exotiques et marchés.

---

## Énoncés

### ★ Niveau 1 — Fondamentaux

**E1.** Tu achètes 5 contrats de call strike 50 (quotité 100) à 2,40 €. À l'échéance, l'action vaut 55,80 €. Quel est ton P&L ?

**E2.** Un put strike 40 coûte 1,85 €. Quel est le point mort ? Quelle est la perte maximale du vendeur par action ?

**E3.** Spot 100, strike 100, 1 an, taux 3 %, pas de dividende. Le call vaut 9,41. Combien doit valoir le put ?

**E4.** Les calls de strikes 90, 100 et 110 (même échéance) valent 13,0 ; 7,5 ; 1,5. Y a-t-il un arbitrage ?

**E5.** Une vol de 24 % correspond à quel mouvement quotidien « normal » ?

### ★★ Niveau 2 — Pricing et grecques

**E6.** Arbre à une période : spot 50, hausse ×1,2, baisse ×0,8, taux 0, call strike 50. Prix, delta et probabilité risque-neutre ?

**E7.** Calcule le call Black-Scholes : S = 50, K = 50, T = 6 mois, r = 4 %, σ = 25 %, pas de dividende. Puis le put par la parité.

**E8.** Estime de tête un call ATM 3 mois, vol 32 %, spot 200, taux 0.

**E9.** Tu es vendeur de 200 calls (quotité 100) strike 105, spot 100, 3 mois, vol 25 %, taux 2 %. Combien d'actions achètes-tu pour être delta-neutre ?

**E10.** Un call a un vega de 0,28 € par point. La vol passe de 20 % à 23,5 %. Variation de prix ?

**E11.** Les taux passent de 3 % à 8 % (+5 points). Un call 2 ans ATM (S = 100, vol 20 %) valait 14,07. Estime le nouveau prix avec le rho (0,995 € par point), puis compare avec le vrai prix (19,42). Pourquoi l'écart ?

### ★★★ Niveau 3 — Trading et couverture

**E12.** Tu es long un call ATM 1 mois couvert en delta (gamma 0,0696, theta −0,038 €/jour, spot 100). Le spot bouge de 1,5 % dans la journée. Ton P&L net ?

**E13.** Tu as acheté un straddle 3 mois à 20 % de vol. La vol réalisée sur la période est de 26 %. Vega du straddle : 0,40 € par point. P&L moyen attendu si tu couvres en delta ?

**E14.** Short strangle 95/105 encaissé 3,98 €. Un mois plus tard, le spot est à 105, la position vaut 4,55 € et son delta est −0,43. Que fais-tu et pourquoi ?

**E15.** Straddle ATM 2 mois à 30 % de vol, spot 80. Quel mouvement le marché price-t-il ?

**E16.** Résultats demain. Straddle 7 jours à 60 % de vol ; vol normale du titre 30 %. Quel mouvement est pricé pour le jour J ?

**E17.** Bull call spread 95/105, 6 mois, vol 22 %, taux 3 %, spot 100 : coût 5,01 €. Points mort, gain max, perte max ?

### ★★★★ Niveau 4 — Exotiques et marchés

**E18.** Un up-and-out call strike 100 barrière 130 vaut 2,18 ; le call vanille 11,35. Que vaut l'up-and-in ?

**E19.** Tu vends 10 puts OESX cotés 101 points. Combien encaisses-tu ? Et si le spread acheteur-vendeur est de 0,6 point de vol et le vega du put 8,7 points d'indice par point de vol, combien coûte l'aller-retour ?

**E20.** Future Euribor à 97,50. Tu crains une baisse des taux. Call ou put sur le future ? Pourquoi ?

**E21.** EURUSD : ATM 8 %, RR 25Δ = −1,2 %, BF 25Δ = 0,35 %. Vols du put et du call 25Δ ?

**E22.** Call américain strike 90 sur une action à 100, dividende de 8 € dans 6 mois, taux 3 %. La règle de Merton autorise-t-elle l'exercice anticipé juste avant le dividende ?

**E23.** Variance swap : nominal vega 100 000 €, strike 20, vol réalisée 25. Payoff ? Et l'approximation linéaire ?

**E24.** Put worst-of sur 3 actions : sa valeur monte ou baisse si la corrélation passe de 0,8 à 0,3 ? Qui est long ou short corrélation dans un autocall worst-of ?

---

## Indices

- **E1** : payoff par action, moins la prime, fois la quotité, fois le nombre de contrats.
- **E3** : $C - P = S - Ke^{-rT}$.
- **E4** : regarde le butterfly 90/100/110 : $C_{90} - 2C_{100} + C_{110}$ doit être ≥ 0.
- **E5** : divise par 16 (≈ √252).
- **E6** : $\Delta = (V_u - V_d)/(S_u - S_d)$ ; $p = (1 - d)/(u - d)$ avec r = 0.
- **E8** : $0{,}4 \times S \times \sigma\sqrt T$.
- **E9** : delta × nombre d'options.
- **E11** : rho est une dérivée locale ; un choc de 5 points est grand et le rho lui-même augmente avec le taux.
- **E12** : $\frac12\Gamma(dS)^2 + \Theta$.
- **E13** : P&L ≈ vega × (σ réalisée − σ implicite).
- **E15** : straddle ≈ 0,8 × S × σ√T.
- **E16** : variance totale avant − variance des jours normaux = variance du jour J.
- **E18** : parité in-out.
- **E20** : prix du future = 100 − taux.
- **E21** : $\sigma_{C} = ATM + BF + RR/2$, $\sigma_P = ATM + BF - RR/2$.
- **E22** : compare D à $K(1 - e^{-r\delta t})$.
- **E23** : $N_{var} = N_{vega}/(2K)$.

## Solutions

**E1.** Payoff 5,80 − prime 2,40 = 3,40 € par action × 100 × 5 = **+1 700 €**.

**E2.** Point mort 40 − 1,85 = **38,15**. Perte max du vendeur = 40 − 1,85 = **38,15 €** par action (action à 0).

**E3.** $P = C - S + Ke^{-rT} = 9{,}41 - 100 + 97{,}04 =$ **6,46 €** (6,4580 exactement).

**E4.** Butterfly : 13,0 − 2 × 7,5 + 1,5 = **−0,5 < 0** : on reçoit 0,5 € pour un payoff toujours ≥ 0. **Arbitrage** : acheter le 90 et le 110, vendre deux 100 (violation de la convexité).

**E5.** 24/16 = **1,5 %** par jour.

**E6.** $S_u$ = 60 (payoff 10), $S_d$ = 40 (payoff 0). Δ = 10/20 = **0,5**. Cash = 0 − 0,5 × 40 = −20 (emprunt). Prix = 0,5 × 50 − 20 = **5 €**. $p$ = (1 − 0,8)/0,4 = **0,5**, et 0,5 × 10 = 5 ✓.

**E7.** $d_1 = [0 + (0{,}04 + 0{,}03125)\times0{,}5]/(0{,}25\times0{,}7071) = 0{,}2015$ ; $d_2 = 0{,}0247$. Call = **4,00 €** (4,0040) ; put = 4,0040 − 50 + 50e^{−0,02} = **3,01 €**.

**E8.** 0,4 × 200 × 0,32 × 0,5 = **12,8 €**.

**E9.** Delta du call = 0,3867 → 0,3867 × 200 × 100 = **≈ 7 734 actions** à acheter.

**E10.** 0,28 × 3,5 = **+0,98 €**.

**E11.** Estimation : 14,07 + 5 × 0,995 = **19,05**. Vrai prix **19,42**. Écart de 0,37 : le rho **augmente** avec le taux (convexité en taux : un taux plus haut augmente aussi le delta du forward), donc l'approximation linéaire sous-estime. Pour un choc de 5 points, toujours **revaloriser complètement** (labo de scénarios).

**E12.** dS = 1,5 € ; gamma : ½ × 0,0696 × 1,5² = 0,0783 ; theta −0,038 → **+0,040 €** par option. Le mouvement (1,5 %) dépasse le point mort (≈ 1,05 % par jour calendaire à 20 % de vol).

**E13.** 0,40 × (26 − 20) = **≈ +2,40 €** par straddle (approximation : le vrai P&L dépend du chemin).

**E14.** P&L = 3,98 − 4,55 = −0,57 € (14 % du crédit), mais delta −0,43 > 0,30 : la position est devenue un pari baissier non voulu. **Couvrir le delta** (acheter 0,43 action par strangle) ou **rouler le call** plus haut. Ne pas vendre plus de calls (module 11, cas 5).

**E15.** Approximation : 0,8 × 80 × 0,30 × √(2/12) = 7,84 € ; prix exact **7,81 €**, soit un mouvement pricé de **≈ 9,8 %** du spot d'ici l'échéance.

**E16.** $\sqrt{0{,}6^2\times7 - 0{,}3^2\times6} = 1{,}407$ (vol annualisée du jour J, 140,7 %) → mouvement pricé 1,407/√365 = **≈ 7,4 %**.

**E17.** Point mort 95 + 5,01 = **100,01** ; gain max 10 − 5,01 = **4,99 €** ; perte max **5,01 €**.

**E18.** Up-and-in = vanille − up-and-out = 11,35 − 2,18 = **9,17**.

**E19.** 10 × 101 × 10 € = **10 100 €** encaissés. Coût d'aller-retour ≈ 0,6 × 8,7 = 5,2 points × 10 € × 10 contrats = **≈ 522 €**.

**E20.** Une baisse des taux fait **monter** le future (100 − taux) → acheter un **call sur le future** (c'est un floor sur le taux).

**E21.** Put 25Δ : 8 + 0,35 + 0,6 = **8,95 %** ; call 25Δ : 8 + 0,35 − 0,6 = **7,75 %**.

**E22.** Seuil : 90 × (1 − e^{−0,03×0,5}) = 1,34 € < 8 € → oui, l'exercice anticipé **peut** être optimal (l'arbre le confirme : américain 12,78 contre européen 9,79).

**E23.** $N_{var}$ = 100 000/(2 × 20) = 2 500 € par point de variance ; payoff = 2 500 × (625 − 400) = **562 500 €**. Approximation linéaire : 100 000 × 5 = 500 000 € (la variance est convexe en vol).

**E24.** Corrélation plus basse → le pire actif est pire → le put worst-of **monte**. L'investisseur (qui vend le put) est **long corrélation** ; la banque (qui l'achète) est **short corrélation**.
