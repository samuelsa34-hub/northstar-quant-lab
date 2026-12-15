"""optionslab — Librairie pédagogique pour maîtriser les options de A à Z.

Modules :
    black_scholes      prix BSM, Black-76, Garman-Kohlhagen, parité
    greeks             grecques analytiques + numériques
    implied_vol        vol implicite (Newton + Brent)
    binomial           arbres CRR / trinomial, américaines
    monte_carlo        GBM, antithétiques, contrôle, asiatiques, Longstaff-Schwartz
    finite_difference  Crank-Nicolson (européennes et américaines)
    strategies         60+ stratégies (classiques et rares) : payoff, P&L, grecques
    volatility         vol historique, EWMA, GARCH, SVI, densité implicite
    hedging            simulation de delta-hedging, gamma vs theta
    exotics            digitales, barrières, lookback, quanto, autocall, worst-of, cliquet...
    vol_derivatives    variance swaps, VIX, vol swaps
    models             Merton, Heston, SABR, Dupire
    risk               book de grecques, matrices de scénarios, P&L explain, VaR
"""
from .black_scholes import bs_price, bs_call, bs_put, d1_d2, black76_price, garman_kohlhagen_price, forward_price
from .greeks import greeks as all_greeks, delta, gamma, vega, theta, rho, vanna, volga, charm
from .implied_vol import implied_vol

__version__ = "1.0.0"
