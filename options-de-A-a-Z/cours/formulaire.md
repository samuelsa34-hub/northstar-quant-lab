# Formulaire — toutes les formules du cours sur une page

**Notations** : $S$ spot (€), $K$ strike (€), $T$ maturité (années), $r$ taux continu (/an), $q$ dividende continu (/an), $\sigma$ vol (/√an), $F = Se^{(r-q)T}$ forward, $N$ répartition normale, $n$ densité normale, $\tau$ temps restant.

## Payoffs et parité
| | Formule |
|---|---|
| Call / put | $(S_T - K)^+$ / $(K - S_T)^+$ |
| Parité | $C - P = Se^{-qT} - Ke^{-rT}$ |
| Bornes call | $\max(Se^{-qT} - Ke^{-rT}, 0) \le C \le Se^{-qT}$ |
| Bornes put | $\max(Ke^{-rT} - Se^{-qT}, 0) \le P \le Ke^{-rT}$ |
| Box | $(K_2 - K_1)e^{-rT}$ |

## Binomial (CRR)
$u = e^{\sigma\sqrt{dt}}$, $d = 1/u$, $p = \dfrac{e^{(r-q)dt} - d}{u - d}$, $V = e^{-r\,dt}[pV_u + (1-p)V_d]$, $\Delta = \dfrac{V_u - V_d}{S(u-d)}$

## Processus
GBM : $dS/S = \mu\,dt + \sigma\,dW$ ; $S_T = S_0\exp[(\mu - \sigma^2/2)T + \sigma\sqrt T Z]$
Itô : $df = f_t\,dt + f_S\,dS + \frac{1}{2}f_{SS}\,\sigma^2S^2dt$
Pricing : $V_0 = e^{-rT}\mathbb{E}^{\mathbb{Q}}[\text{payoff}]$, drift $r - q$ sous $\mathbb{Q}$

## Black-Scholes-Merton
$$d_{1,2} = \frac{\ln(S/K) + (r - q \pm \sigma^2/2)T}{\sigma\sqrt T}$$
$$C = Se^{-qT}N(d_1) - Ke^{-rT}N(d_2), \qquad P = Ke^{-rT}N(-d_2) - Se^{-qT}N(-d_1)$$
EDP : $\Theta + (r-q)S\Delta + \frac{1}{2}\sigma^2S^2\Gamma = rV$
Black-76 : $C = e^{-rT}[FN(d_1) - KN(d_2)]$ · Garman-Kohlhagen : $q = r_f$
ATM : $C \approx 0{,}4\,S\sigma\sqrt T$ · Straddle ATM ≈ $0{,}8\,S\sigma\sqrt T$

## Grecques (call ; put entre crochets)
| Grecque | Formule |
|---|---|
| Delta | $e^{-qT}N(d_1)$ [$e^{-qT}(N(d_1) - 1)$] |
| Gamma | $e^{-qT}n(d_1)/(S\sigma\sqrt T)$ |
| Vega | $Se^{-qT}n(d_1)\sqrt T$ (÷100 par point) |
| Theta | $-\frac{Se^{-qT}n(d_1)\sigma}{2\sqrt T} - rKe^{-rT}N(d_2) + qSe^{-qT}N(d_1)$ (÷365 par jour) |
| Rho | $KTe^{-rT}N(d_2)$ [$-KTe^{-rT}N(-d_2)$] |
| Vanna | $-e^{-qT}n(d_1)d_2/\sigma$ |
| Volga | $\mathcal{V}d_1d_2/\sigma$ |
| Relations | $\mathcal{V} = \Gamma\sigma S^2T$ ; $\Theta = -\frac{1}{2}\sigma^2S^2\Gamma$ (r = q = 0) |

## Volatilité
Close-close : $\sigma = \sqrt{252}\,\text{std}(\ln C_t/C_{t-1})$ · Règle des 16 : $\sigma_{jour} \approx \sigma/16$
EWMA : $\sigma_t^2 = \lambda\sigma_{t-1}^2 + (1-\lambda)r_{t-1}^2$ · GARCH : $\sigma_t^2 = \omega + \alpha r_{t-1}^2 + \beta\sigma_{t-1}^2$, $V_L = \omega/(1-\alpha-\beta)$
Vol forward : $\sigma_{fwd}^2 = (\sigma_2^2T_2 - \sigma_1^2T_1)/(T_2 - T_1)$
SVI : $w(k) = a + b[\rho(k-m) + \sqrt{(k-m)^2 + s^2}]$ · Densité : $q(K) = e^{rT}\partial^2C/\partial K^2$
Dupire : $\sigma_{loc}^2 = \dfrac{C_T + (r-q)KC_K + qC}{\frac{1}{2}K^2C_{KK}}$

## Couverture
P&L delta-hedgé : $\frac{1}{2}\Gamma S^2(\sigma_r^2 - \sigma_i^2)dt$ · Point mort quotidien : $\sigma_i\sqrt{dt}$
Erreur discrète : $\approx\sqrt{\pi/4}\,\mathcal{V}\sigma/\sqrt n$ · Leland : $\sigma_L^2 = \sigma^2(1 + \sqrt{2/\pi}\,k/(\sigma\sqrt{\delta t}))$
Taylor : $dV \approx \Delta dS + \frac{1}{2}\Gamma dS^2 + \mathcal{V}d\sigma + \Theta dt + \rho\,dr + \text{Vanna}\,dSd\sigma + \frac{1}{2}\text{Volga}\,d\sigma^2$

## Exotiques
Digitale cash : $Qe^{-rT}N(d_2)$ ; avec smile : $-\mathcal{V}\,\partial\sigma/\partial K$ en plus
Asset-or-nothing : $Se^{-qT}N(d_1)$ ; call = AoN − K·CoN
Barrière : in + out = vanille ; BGK : $H e^{\pm0{,}5826\sigma\sqrt{dt}}$
Margrabe : $\sigma^2 = \sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2$
Quanto : $q_{eff} = q + \rho_{S,FX}\sigma_S\sigma_{FX}$
Asiatique géométrique : $\sigma_a = \sigma\sqrt{(n+1)(2n+1)/(6n^2)}$

## Volatilité comme actif
Var swap : $N_{var}(\sigma_r^2 - K_{var})$, $N_{vega} = 2KN_{var}$
$K_{var} = \frac{2e^{rT}}{T}\left[\int_0^F \frac{P}{K^2}dK + \int_F^\infty\frac{C}{K^2}dK\right]$ · Vol swap : $K_{vol} \approx \sqrt{K_{var}} - \frac{\text{Var}(\sigma^2)}{8K_{var}^{3/2}}$
Indice : $\sigma_I^2 = \sum w_i^2\sigma_i^2 + \sum_{i\ne j}w_iw_j\rho_{ij}\sigma_i\sigma_j$

## Monte-Carlo
$\hat V \pm 1{,}96\,\hat\sigma/\sqrt M$ · Contrôle : $\hat V - b(\hat Y - \mathbb{E}Y)$, $b = \text{Cov}/\text{Var}$ · Cholesky : $\tilde Z = LZ$, $LL^\top = \rho$
