# Module 17 — 60 questions d'entretien Front Office (avec réponses)

> Classées par niveau. Entraîne-toi à répondre **à voix haute en moins d'une minute**, puis vérifie. Les numéros renvoient aux modules du cours.

---

## Niveau 1 — Fondamentaux (sales, junior trader)

1. **Qu'est-ce qu'une option ?** → Un droit, pas une obligation, d'acheter (call) ou vendre (put) un sous-jacent à un prix fixé, jusqu'à/à une date donnée, contre une prime. (01)
2. **Perte max de l'acheteur d'un call ? Du vendeur ?** → La prime ; illimitée. (01)
3. **Valeur intrinsèque vs valeur temps ?** → Intrinsèque = gain d'un exercice immédiat ; valeur temps = prime − intrinsèque, maximale ATM. (01)
4. **Européenne vs américaine ?** → Exercice à l'échéance seulement vs à tout moment. (01)
5. **Énonce la parité call-put.** → $C - P = Se^{-qT} - Ke^{-rT}$. (02)
6. **Que se passe-t-il pour un call quand la vol monte ? Et un put ?** → Les deux montent (vega > 0). (05)
7. **Quels sont les paramètres de Black-Scholes ?** → $S, K, T, r, q, \sigma$ ; seul $\sigma$ n'est pas observable. (05)
8. **Qu'est-ce que le delta ?** → $\partial V/\partial S$ ; nombre d'actions pour couvrir ; ≈ probabilité d'exercice. (06)
9. **Delta d'un call ATM ?** → ≈ 0,5 (un peu plus). D'un put ATM ? ≈ −0,5. (06)
10. **Qu'est-ce que le theta ?** → La perte de valeur due au temps qui passe ; négatif pour un acheteur. (06)
11. **Prix approximatif d'un call ATM 1 an, vol 20 %, spot 100 ?** → 0,4 × 100 × 0,2 = 8. (05)
12. **Vol 32 %, mouvement quotidien typique ?** → 2 % (règle des 16). (07)
13. **Qu'est-ce qu'un straddle ?** → Call + put même strike ; pari sur l'amplitude. (08)
14. **Bull call spread : construction, gain max, perte max ?** → +C(K1) −C(K2) ; $K_2 - K_1 - D$ ; $D$. (08)
15. **Comment se protéger d'une baisse sans payer de prime ?** → Collar zéro coût. (08)

## Niveau 2 — Pricing et grecques (trader, structureur)

16. **Démontre la parité call-put.** → Deux portefeuilles au payoff $\max(S_T, K)$. (02)
17. **Pourquoi n'exerce-t-on jamais un call américain sans dividende avant l'échéance ?** → On perd la valeur temps et les intérêts sur $K$. (02)
18. **Pourquoi un put américain peut-il être exercé tôt ?** → Toucher $K$ plus tôt rapporte des intérêts ; le gain futur est borné. (02)
19. **Explique la réplication dans un arbre à une période.** → $\Delta = (V_u - V_d)/(S_u - S_d)$, le reste en cash ; prix = coût du portefeuille. (03)
20. **Pourquoi la vraie probabilité de hausse n'intervient pas ?** → Réplication dans tous les états. (03)
21. **Que représentent $N(d_1)$ et $N(d_2)$ ?** → Delta ; probabilité risque-neutre d'exercice. (05)
22. **Pourquoi gamma est-il le même pour un call et un put ?** → La parité est linéaire en $S$. (06)
23. **Comment évolue le gamma d'une option ATM quand l'échéance approche ?** → Il explose (∝ $1/\sqrt T$). (06)
24. **Et le vega ?** → Il diminue (∝ $\sqrt T$). (06)
25. **Relation entre theta et gamma ?** → $\Theta = -\frac{1}{2}\sigma^2S^2\Gamma$ (r = q = 0). (04, 06)
26. **Qu'est-ce que la vanna ? La volga ?** → $\partial\Delta/\partial\sigma$ ; $\partial\mathcal{V}/\partial\sigma$. Instruments : risk reversal ; butterfly. (06)
27. **Peut-on couvrir le gamma avec l'action ?** → Non (gamma nul), il faut une option. (06, 10)
28. **D'où vient le $-\sigma^2/2$ dans le GBM ?** → Lemme d'Itô appliqué à $\ln S$ (Jensen). (04)
29. **Comment calcule-t-on une vol implicite ?** → Newton-Raphson avec vega, repli bissection. (07)
30. **Pourquoi le smile existe-t-il en equity ?** → Demande de protection, sauts à la baisse, corrélation négative spot/vol. (07)

## Niveau 3 — Trading de volatilité (trader options)

31. **Écris le P&L d'une option delta-hedgée.** → $\frac{1}{2}\Gamma S^2(\sigma_r^2 - \sigma_i^2)dt$. (10)
32. **Tu es long un straddle couvert ; le marché ne bouge pas. P&L ?** → Négatif : theta sans gain de gamma. (10)
33. **Même vol réalisée moyenne, P&L différents : pourquoi ?** → Le P&L est pondéré par le gamma au moment des mouvements (chemin). (10)
34. **Couvrir 4× plus souvent divise l'erreur par ?** → 2. (10)
35. **Qu'est-ce que le pin risk ? Que fais-tu à J-1 ?** → Incertitude de delta et d'assignation au strike ; réduire/racheter le gamma short. (11)
36. **Straddle 1 semaine avant résultats à 60 % de vol, vol normale 30 %. Que price le marché ?** → Un move d'environ 7 % le jour J. (11)
37. **Qu'est-ce que le vol crush ?** → L'effondrement de la vol implicite après un événement. (11)
38. **Comment trader la pente du skew sans risque directionnel ?** → Risk reversal delta-hedgé. (09)
39. **Comment trader la structure par terme ?** → Calendar spread. (08)
40. **Pourquoi un vendeur de strangle doit-il regarder une matrice de scénarios ?** → Les grecques locales cachent le risque de queue. (16)
41. **Sticky strike vs sticky delta ?** → Vol fixe par strike vs smile qui suit le spot ; impact sur le delta. (07)
42. **Delta ajusté du skew pour un call en equity : plus grand ou plus petit que BS ?** → Plus petit (la vol baisse quand le spot monte). (07)
43. **Vol implicite 20 %, tu penses que la réalisée sera 25 %. Que fais-tu et combien gagnes-tu ?** → Acheter l'option et la couvrir ; ≈ vega × 5 points. (10)

## Niveau 4 — Exotiques, structurés, quant

44. **Comment couvrir une digitale ?** → Call spread serré, surcouvert. (13)
45. **Effet du skew sur le prix d'une digitale call ?** → Skew négatif ⇒ digitale plus chère ($-\mathcal{V}\,\partial\sigma/\partial K > 0$). (13)
46. **Knock-in + knock-out = ?** → Vanille. (13)
47. **Delta d'un up-and-out call près de la barrière ?** → Négatif. (13)
48. **Put worst-of : sensibilité à la corrélation ?** → Prix décroissant avec la corrélation. (13)
49. **Quels risques porte la banque qui émet des autocalls ?** → Long put DI (vega, gamma de barrière), dividendes, corrélation (worst-of), modèle. (13)
50. **Que se passe-t-il pour le hedge d'un DIP quand la barrière est touchée ?** → Le delta saute (de < −1 à ≈ −1) : vente massive de sous-jacent. (11)
51. **Pourquoi le strike d'un var swap est-il au-dessus de la vol ATM ?** → Pondération 1/K² des puts OTM chers. (14)
52. **Var swap vs vol swap : lequel a le strike le plus haut ?** → Var swap (convexité). (14)
53. **Qu'est-ce qu'un trade de dispersion ?** → Short vol indice, long vol composants = short corrélation. (14)
54. **Qu'est-ce que la vol locale ?** → $\sigma(S,t)$ unique qui reprice les vanilles (Dupire). (15)
55. **Comment Heston crée-t-il un skew ?** → $\rho < 0$. Le smile ? via la vol of vol. (15)
56. **Pourquoi un cliquet est-il sensible au modèle ?** → Dépend du skew forward. (13, 15)
57. **Comment pricer une américaine en Monte-Carlo ?** → Longstaff-Schwartz. (12)
58. **Comment simuler deux actifs corrélés ?** → Cholesky. (12)
59. **Qu'est-ce qu'un quanto ?** → Option sur actif étranger payée à change fixe ; ajustement $-\rho\sigma_S\sigma_{FX}$ du drift. (13)
60. **Densité risque-neutre à partir des prix d'options ?** → $e^{rT}\partial^2C/\partial K^2$ (Breeden-Litzenberger). (07)

## Brainteasers classiques

- **Un call vaut 5, le put même strike 3, spot 100, strike 100, r = 0. Arbitrage ?** → $C - P = 2 \neq S - K = 0$ → conversion : vendre call, acheter put, acheter action → +2 sans risque.
- **Quel est le prix d'une option qui paie $S_T^2$ ?** → $e^{-rT}S^2e^{(2(r-q)+\sigma^2)T}$ (moment d'ordre 2 d'une log-normale).
- **Option qui paie 1 si $S_T > K$, avec $\sigma \to 0$ ?** → $e^{-rT}$ si $F > K$, 0 sinon.
- **Un call ATM 1 an vaut 8 ; combien vaut un call ATM 4 ans (r = 0, même vol) ?** → ≈ 16 (∝ $\sqrt T$).
- **Que vaut un call de strike 0 ?** → $Se^{-qT}$ (l'action sans les dividendes).

## Conseils pour l'entretien

1. **Toujours commencer par l'intuition**, puis la formule, puis un ordre de grandeur.
2. **Penser en grecques** : toute question de trading se ramène à « quel est mon delta/gamma/vega/theta et que fais-je ».
3. **Savoir calculer de tête** : $0{,}4S\sigma\sqrt T$, règle des 16, $\sqrt T$ pour vega, $1/\sqrt T$ pour gamma.
4. **Connaître l'actualité** : niveau du VIX/VSTOXX, forme du skew, événements de marché récents.
5. **Relier à ton expérience** (ex. dérivés listés cross-asset : Euro Stoxx, Bund, SOFR, matières premières) : expliquer comment un client utilise ces options.
