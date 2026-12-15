"""
strategies.py — Construire, pricer et analyser n'importe quelle stratégie d'options.
====================================================================================

Une stratégie = une somme de "jambes" (legs). Comme le prix, le payoff et les
grecques sont LINÉAIRES en les positions, tout s'additionne :
    Payoff(stratégie) = somme des quantités x payoff(jambe)
    Delta(stratégie)  = somme des quantités x delta(jambe)   ... etc.

Le catalogue `CATALOG` reprend la classification de Kakushadze & Serur,
"151 Trading Strategies" (2018), section 2 (Options), avec le vocabulaire
français et les vues de marché associées. Les strikes sont paramétrés par un
spot de référence S0 et un écart `w` (en % de S0) pour être réutilisables.

Exemple
-------
>>> from optionslab.strategies import CATALOG
>>> strat = CATALOG["iron_condor_short"](S0=100, w=0.05, T=0.25, r=0.03, sigma=0.2)
>>> strat.summary()
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .black_scholes import bs_price
from . import greeks as G

__all__ = ["Leg", "Strategy", "CATALOG", "VIEWS"]


@dataclass
class Leg:
    """Une jambe : kind in {'call','put','stock'}, qty > 0 achat / < 0 vente.

    K     : strike (ignoré pour 'stock')
    T     : maturité de la jambe (années) — permet calendaires/diagonales
    sigma : vol implicite de la jambe (permet de modéliser le smile)
    """
    kind: str
    qty: float
    K: float = 0.0
    T: float = 0.25
    sigma: float = 0.2

    def payoff(self, ST):
        ST = np.asarray(ST, float)
        if self.kind == "stock":
            return self.qty * ST
        if self.kind == "call":
            return self.qty * np.maximum(ST - self.K, 0)
        return self.qty * np.maximum(self.K - ST, 0)

    def value(self, S, t, r, q=0.0, vol_shift=0.0):
        """Valeur de marché à la date t (0 <= t <= T) au spot S (BSM)."""
        S = np.asarray(S, float)
        if self.kind == "stock":
            return self.qty * S
        tau = max(self.T - t, 0.0)
        return self.qty * bs_price(S, self.K, tau, r, self.sigma + vol_shift, q, self.kind)

    def greek(self, name, S, t, r, q=0.0):
        if self.kind == "stock":
            return self.qty * (1.0 if name == "delta" else 0.0) * np.ones_like(np.asarray(S, float))
        tau = max(self.T - t, 1e-8)
        f = getattr(G, name)
        if name in ("gamma", "vega", "vanna", "volga"):
            return self.qty * f(S, self.K, tau, r, self.sigma, q)
        return self.qty * f(S, self.K, tau, r, self.sigma, q, option=self.kind)


@dataclass
class Strategy:
    name: str
    legs: list
    S0: float
    r: float = 0.03
    q: float = 0.0
    view: str = ""
    description: str = ""
    premium: float = field(init=False)

    def __post_init__(self):
        # Prime nette payée aujourd'hui (>0 = débit, <0 = crédit). L'action est
        # comptée à S0 (on l'achète / la vend au comptant).
        self.premium = float(sum(np.asarray(l.value(self.S0, 0.0, self.r, self.q)) for l in self.legs))

    # ---------- À l'échéance ----------
    def payoff(self, ST):
        return sum(l.payoff(ST) for l in self.legs)

    def pnl_at_expiry(self, ST):
        """P&L à l'échéance = payoff - prime nette (on ignore le coût de portage de la prime)."""
        return self.payoff(ST) - self.premium

    def value(self, S, t=0.0, vol_shift=0.0):
        return sum(l.value(S, t, self.r, self.q, vol_shift) for l in self.legs)

    def pnl(self, S, t=0.0, vol_shift=0.0):
        """P&L mark-to-market à la date t (avant échéance) : valeur(t) - prime initiale."""
        return self.value(S, t, vol_shift) - self.premium

    def greeks(self, S=None, t=0.0):
        S = self.S0 if S is None else S
        out = {}
        for g in ("delta", "gamma", "vega", "theta", "rho", "vanna", "volga"):
            out[g] = float(sum(np.asarray(l.greek(g, S, t, self.r, self.q)) for l in self.legs))
        return out

    # ---------- Analyse ----------
    def breakevens(self, lo=None, hi=None, n=20001):
        """Points morts à l'échéance (zéros du P&L), trouvés numériquement."""
        Tmin = min((l.T for l in self.legs if l.kind != "stock"), default=0)
        lo = lo or 0.01 * self.S0
        hi = hi or 3.0 * self.S0
        x = np.linspace(lo, hi, n)
        if all(l.T == Tmin for l in self.legs if l.kind != "stock"):
            y = self.pnl_at_expiry(x)
        else:  # calendaire : on évalue à la première échéance
            y = self.pnl(x, t=Tmin)
        s = np.sign(y)
        idx = np.where(s[:-1] * s[1:] < 0)[0]
        return [float(x[i] - y[i] * (x[i + 1] - x[i]) / (y[i + 1] - y[i])) for i in idx]

    def max_profit_loss(self, lo=None, hi=None):
        """Max gain / max perte sur [lo, hi] + indication si non borné."""
        lo = lo or 1e-6
        hi = hi or 5.0 * self.S0
        x = np.linspace(lo, hi, 50001)
        y = self.pnl_at_expiry(x)
        slope_up = y[-1] - y[-2]
        slope_lo = y[1] - y[0]
        mp = "illimité" if slope_up > 1e-9 else round(float(y.max()), 4)
        ml = "illimitée" if slope_up < -1e-9 else round(float(y.min()), 4)
        return {"max_profit": mp, "max_loss": ml, "slope_low": round(float(slope_lo / (x[1] - x[0])), 2),
                "slope_high": round(float(slope_up / (x[1] - x[0])), 2)}

    def summary(self):
        g = self.greeks()
        out = {"name": self.name, "view": self.view, "premium": round(self.premium, 4),
               "breakevens": [round(b, 2) for b in self.breakevens()]}
        out.update(self.max_profit_loss())
        out.update({k: round(v, 4) for k, v in g.items()})
        return out


# ---------------------------------------------------------------------------
# Catalogue des stratégies (Kakushadze & Serur 2018, §2 ; Hull ch. 12 ;
# Bouzoubaa & Osseiran ch. 6)
# ---------------------------------------------------------------------------
VIEWS = {
    "haussier": "gagne si le sous-jacent monte",
    "baissier": "gagne si le sous-jacent baisse",
    "long vol": "gagne si le sous-jacent bouge beaucoup (ou si la vol implicite monte)",
    "short vol": "gagne si le sous-jacent reste stable (encaisse le theta)",
    "couverture": "protège une position existante",
}


def _mk(name, view, desc, legs_fn):
    def factory(S0=100.0, w=0.05, T=0.25, r=0.03, sigma=0.20, q=0.0, T2=None):
        k = lambda m: round(S0 * (1 + m * w), 6)  # strike à m écarts de S0
        legs = legs_fn(k, S0, T, sigma, T2 or 2 * T)
        return Strategy(name, legs, S0, r, q, view, desc)
    factory.__doc__ = f"{name} — vue : {view}. {desc}"
    return factory


C = lambda qty, K, T, s: Leg("call", qty, K, T, s)
P = lambda qty, K, T, s: Leg("put", qty, K, T, s)
STK = lambda qty: Leg("stock", qty)

CATALOG = {
    # --- Briques de base
    "long_call": _mk("Achat de call", "haussier", "Pari directionnel à perte limitée à la prime.",
                     lambda k, S0, T, s, T2: [C(1, k(0), T, s)]),
    "long_put": _mk("Achat de put", "baissier", "Pari baissier ou assurance, perte limitée à la prime.",
                    lambda k, S0, T, s, T2: [P(1, k(0), T, s)]),
    "short_call": _mk("Vente de call nu", "short vol", "Encaisse la prime ; risque illimité à la hausse.",
                      lambda k, S0, T, s, T2: [C(-1, k(1), T, s)]),
    "short_put": _mk("Vente de put", "haussier", "Encaisse la prime ; équivaut à vouloir acheter à K - prime.",
                     lambda k, S0, T, s, T2: [P(-1, k(-1), T, s)]),
    # --- Couvertures
    "covered_call": _mk("Covered call (achat-écriture)", "short vol", "Action + vente de call OTM : rendement contre plafond de gain.",
                        lambda k, S0, T, s, T2: [STK(1), C(-1, k(1), T, s)]),
    "covered_put": _mk("Covered put", "baissier", "Vente à découvert + vente de put OTM.",
                       lambda k, S0, T, s, T2: [STK(-1), P(-1, k(-1), T, s)]),
    "protective_put": _mk("Protective put", "couverture", "Action + achat de put : assurance de portefeuille (plancher).",
                          lambda k, S0, T, s, T2: [STK(1), P(1, k(-1), T, s)]),
    "protective_call": _mk("Protective call", "couverture", "Vente à découvert + achat de call : plafonne la perte.",
                           lambda k, S0, T, s, T2: [STK(-1), C(1, k(1), T, s)]),
    "collar": _mk("Collar (tunnel)", "couverture", "Action + put OTM acheté financé par call OTM vendu.",
                  lambda k, S0, T, s, T2: [STK(1), P(1, k(-1), T, s), C(-1, k(1), T, s)]),
    # --- Spreads verticaux
    "bull_call_spread": _mk("Bull call spread", "haussier", "Call K1 acheté, call K2>K1 vendu (débit).",
                            lambda k, S0, T, s, T2: [C(1, k(0), T, s), C(-1, k(1), T, s)]),
    "bull_put_spread": _mk("Bull put spread", "haussier", "Put K2 vendu, put K1<K2 acheté (crédit).",
                           lambda k, S0, T, s, T2: [P(-1, k(0), T, s), P(1, k(-1), T, s)]),
    "bear_call_spread": _mk("Bear call spread", "baissier", "Call K1 vendu, call K2>K1 acheté (crédit).",
                            lambda k, S0, T, s, T2: [C(-1, k(0), T, s), C(1, k(1), T, s)]),
    "bear_put_spread": _mk("Bear put spread", "baissier", "Put K2 acheté, put K1<K2 vendu (débit).",
                           lambda k, S0, T, s, T2: [P(1, k(0), T, s), P(-1, k(-1), T, s)]),
    # --- Synthétiques
    "synthetic_long_forward": _mk("Forward synthétique long", "haussier", "Call K acheté + put K vendu = forward au prix K.",
                                  lambda k, S0, T, s, T2: [C(1, k(0), T, s), P(-1, k(0), T, s)]),
    "synthetic_short_forward": _mk("Forward synthétique court", "baissier", "Call K vendu + put K acheté.",
                                   lambda k, S0, T, s, T2: [C(-1, k(0), T, s), P(1, k(0), T, s)]),
    "risk_reversal_long": _mk("Risk reversal long (long combo)", "haussier", "Call OTM acheté, put OTM vendu : delta + vanna, joue le skew.",
                              lambda k, S0, T, s, T2: [C(1, k(1), T, s), P(-1, k(-1), T, s)]),
    "risk_reversal_short": _mk("Risk reversal court (short combo)", "baissier", "Put OTM acheté, call OTM vendu.",
                               lambda k, S0, T, s, T2: [C(-1, k(1), T, s), P(1, k(-1), T, s)]),
    # --- Ladders
    "bull_call_ladder": _mk("Bull call ladder", "short vol", "Bull call spread financé par un 2e call vendu plus haut.",
                            lambda k, S0, T, s, T2: [C(1, k(0), T, s), C(-1, k(1), T, s), C(-1, k(2), T, s)]),
    "bear_put_ladder": _mk("Bear put ladder", "short vol", "Bear put spread financé par un 2e put vendu plus bas.",
                           lambda k, S0, T, s, T2: [P(1, k(0), T, s), P(-1, k(-1), T, s), P(-1, k(-2), T, s)]),
    # --- Volatilité
    "long_straddle": _mk("Long straddle", "long vol", "Call + put même strike ATM : gagne si gros mouvement.",
                         lambda k, S0, T, s, T2: [C(1, k(0), T, s), P(1, k(0), T, s)]),
    "short_straddle": _mk("Short straddle", "short vol", "Vend call + put ATM : encaisse theta, risque illimité.",
                          lambda k, S0, T, s, T2: [C(-1, k(0), T, s), P(-1, k(0), T, s)]),
    "long_strangle": _mk("Long strangle", "long vol", "Put OTM + call OTM : moins cher que le straddle, besoin d'un plus gros move.",
                         lambda k, S0, T, s, T2: [C(1, k(1), T, s), P(1, k(-1), T, s)]),
    "short_strangle": _mk("Short strangle", "short vol", "Vend put OTM + call OTM.",
                          lambda k, S0, T, s, T2: [C(-1, k(1), T, s), P(-1, k(-1), T, s)]),
    "long_guts": _mk("Long guts", "long vol", "Call ITM + put ITM (strangle 'à l'intérieur').",
                     lambda k, S0, T, s, T2: [C(1, k(-1), T, s), P(1, k(1), T, s)]),
    "strap": _mk("Strap", "long vol", "2 calls + 1 put ATM : long vol avec biais haussier.",
                 lambda k, S0, T, s, T2: [C(2, k(0), T, s), P(1, k(0), T, s)]),
    "strip": _mk("Strip", "long vol", "1 call + 2 puts ATM : long vol avec biais baissier.",
                 lambda k, S0, T, s, T2: [C(1, k(0), T, s), P(2, k(0), T, s)]),
    "call_synthetic_straddle": _mk("Straddle synthétique (calls)", "long vol", "Vente d'une action + 2 calls ATM.",
                                   lambda k, S0, T, s, T2: [STK(-1), C(2, k(0), T, s)]),
    "covered_short_straddle": _mk("Covered short straddle", "haussier", "Covered call + put ATM vendu.",
                                  lambda k, S0, T, s, T2: [STK(1), C(-1, k(0), T, s), P(-1, k(0), T, s)]),
    # --- Ratios
    "call_ratio_backspread": _mk("Call ratio backspread", "long vol", "1 call K1 vendu, 2 calls K2>K1 achetés : explosif à la hausse.",
                                 lambda k, S0, T, s, T2: [C(-1, k(0), T, s), C(2, k(1), T, s)]),
    "put_ratio_backspread": _mk("Put ratio backspread", "long vol", "1 put K2 vendu, 2 puts K1<K2 achetés : explosif à la baisse.",
                                lambda k, S0, T, s, T2: [P(-1, k(0), T, s), P(2, k(-1), T, s)]),
    "ratio_call_spread": _mk("Ratio call spread", "short vol", "1 call K1 acheté, 2 calls K2 vendus.",
                             lambda k, S0, T, s, T2: [C(1, k(0), T, s), C(-2, k(1), T, s)]),
    "ratio_put_spread": _mk("Ratio put spread", "short vol", "1 put K2 acheté, 2 puts K1 vendus.",
                            lambda k, S0, T, s, T2: [P(1, k(0), T, s), P(-2, k(-1), T, s)]),
    # --- Papillons et condors
    "long_call_butterfly": _mk("Long call butterfly", "short vol", "+1 K1, -2 K2, +1 K3 : pari sur un spot qui finit à K2.",
                               lambda k, S0, T, s, T2: [C(1, k(-1), T, s), C(-2, k(0), T, s), C(1, k(1), T, s)]),
    "long_put_butterfly": _mk("Long put butterfly", "short vol", "Même profil avec des puts.",
                              lambda k, S0, T, s, T2: [P(1, k(-1), T, s), P(-2, k(0), T, s), P(1, k(1), T, s)]),
    "short_call_butterfly": _mk("Short call butterfly", "long vol", "Inverse du long butterfly.",
                                lambda k, S0, T, s, T2: [C(-1, k(-1), T, s), C(2, k(0), T, s), C(-1, k(1), T, s)]),
    "iron_butterfly_short": _mk("Iron butterfly (vendeur)", "short vol", "Short straddle + strangle acheté (ailes) : risque borné.",
                                lambda k, S0, T, s, T2: [P(1, k(-1), T, s), P(-1, k(0), T, s), C(-1, k(0), T, s), C(1, k(1), T, s)]),
    "long_call_condor": _mk("Long call condor", "short vol", "+K1 -K2 -K3 +K4 : plateau de gain entre K2 et K3.",
                            lambda k, S0, T, s, T2: [C(1, k(-2), T, s), C(-1, k(-1), T, s), C(-1, k(1), T, s), C(1, k(2), T, s)]),
    "iron_condor_short": _mk("Iron condor (vendeur)", "short vol", "Bull put spread + bear call spread : crédit, risque borné.",
                             lambda k, S0, T, s, T2: [P(1, k(-2), T, s), P(-1, k(-1), T, s), C(-1, k(1), T, s), C(1, k(2), T, s)]),
    "iron_condor_long": _mk("Iron condor (acheteur)", "long vol", "Inverse : débit, gagne si le spot sort de la zone.",
                            lambda k, S0, T, s, T2: [P(-1, k(-2), T, s), P(1, k(-1), T, s), C(1, k(1), T, s), C(-1, k(2), T, s)]),
    # --- Box : arbitrage de taux
    "long_box": _mk("Long box", "couverture", "Bull call spread + bear put spread = zéro-coupon de nominal K2-K1.",
                    lambda k, S0, T, s, T2: [C(1, k(-1), T, s), C(-1, k(1), T, s), P(1, k(1), T, s), P(-1, k(-1), T, s)]),
    # --- Seagulls
    "seagull_bullish": _mk("Seagull haussier (short seagull)", "haussier", "Put OTM vendu finance un call spread : coût ~ 0.",
                           lambda k, S0, T, s, T2: [P(-1, k(-1), T, s), C(1, k(0), T, s), C(-1, k(1), T, s)]),
    "seagull_bearish": _mk("Seagull baissier (long seagull)", "baissier", "Call OTM vendu finance un put spread.",
                           lambda k, S0, T, s, T2: [C(-1, k(1), T, s), P(1, k(0), T, s), P(-1, k(-1), T, s)]),
    # --- Calendaires et diagonales (2 maturités)
    "calendar_call_spread": _mk("Calendar call spread", "short vol", "Vend call court terme, achète call long terme même strike : encaisse le theta rapide.",
                                lambda k, S0, T, s, T2: [C(-1, k(0), T, s), C(1, k(0), T2, s)]),
    "diagonal_call_spread": _mk("Diagonal call spread", "haussier", "Calendaire avec strikes différents.",
                                lambda k, S0, T, s, T2: [C(-1, k(1), T, s), C(1, k(0), T2, s)]),
}

# ---------------------------------------------------------------------------
# Stratégies RARES / atypiques (pratique de desk et retail avancé)
# ---------------------------------------------------------------------------
RARE = {
    "jade_lizard": _mk("Jade lizard", "haussier", "Put OTM vendu + bear call spread vendu. Si crédit total > largeur du call spread : AUCUN risque à la hausse.",
                       lambda k, S0, T, s, T2: [P(-1, k(-0.5), T, s), C(-1, k(1), T, s), C(1, k(1.4), T, s)]),
    "twisted_sister": _mk("Twisted sister (reverse jade lizard)", "baissier", "Call OTM vendu + bull put spread vendu : pas de risque à la baisse si crédit > largeur.",
                          lambda k, S0, T, s, T2: [C(-1, k(0.5), T, s), P(-1, k(-1), T, s), P(1, k(-1.5), T, s)]),
    "big_lizard": _mk("Big lizard", "short vol", "Short straddle ATM + call OTM acheté : supprime le risque illimité à la hausse.",
                      lambda k, S0, T, s, T2: [C(-1, k(0), T, s), P(-1, k(0), T, s), C(1, k(2), T, s)]),
    "broken_wing_butterfly": _mk("Broken-wing butterfly (skip strike)", "haussier", "+1 K1, -2 K2, +1 K4 : aile haute décalée, souvent montée à crédit -> pas de risque à la baisse.",
                                 lambda k, S0, T, s, T2: [C(1, k(-1), T, s), C(-2, k(0), T, s), C(1, k(2), T, s)]),
    "christmas_tree_call": _mk("Christmas tree (calls)", "haussier", "+1 K1, -3 K3, +2 K4 : papillon asymétrique, gain maximal autour de K3.",
                               lambda k, S0, T, s, T2: [C(1, k(-1), T, s), C(-3, k(1), T, s), C(2, k(2), T, s)]),
    "zebra_call": _mk("ZEBRA (zero extrinsic back ratio)", "haussier", "2 calls ITM achetés, 1 call ATM vendu : delta ~1 comme l'action, mais perte limitée et sans valeur temps nette.",
                      lambda k, S0, T, s, T2: [C(2, k(-2), T, s), C(-1, k(0), T, s)]),
    "batman": _mk("Batman (double ratio)", "short vol", "Ratio put spread + ratio call spread : deux bosses de gain (oreilles), risque aux extrêmes.",
                  lambda k, S0, T, s, T2: [P(1, k(-1), T, s), P(-2, k(-2), T, s), C(1, k(1), T, s), C(-2, k(2), T, s)]),
    "conversion": _mk("Conversion (arbitrage)", "couverture", "Action achetée + put K acheté + call K vendu : payoff = K certain. Sert à arbitrer la parité call-put.",
                      lambda k, S0, T, s, T2: [STK(1), P(1, k(0), T, s), C(-1, k(0), T, s)]),
    "reversal": _mk("Reversal (arbitrage)", "couverture", "Inverse de la conversion : vente d'action + call acheté + put vendu.",
                    lambda k, S0, T, s, T2: [STK(-1), C(1, k(0), T, s), P(-1, k(0), T, s)]),
    "double_diagonal": _mk("Double diagonal", "short vol", "Strangle court terme vendu + strangle long terme acheté : profite du theta rapide et d'une hausse de vol longue.",
                           lambda k, S0, T, s, T2: [P(-1, k(-1), T, s), C(-1, k(1), T, s), P(1, k(-2), T2, s), C(1, k(2), T2, s)]),
    "ratio_calendar": _mk("Ratio calendar", "short vol", "2 calls court terme vendus contre 1 call long terme acheté.",
                          lambda k, S0, T, s, T2: [C(-2, k(1), T, s), C(1, k(1), T2, s)]),
    "short_iron_butterfly_long": _mk("Iron butterfly (acheteur)", "long vol", "Long straddle financé par la vente des ailes : long vol à coût réduit.",
                                     lambda k, S0, T, s, T2: [P(-1, k(-1), T, s), P(1, k(0), T, s), C(1, k(0), T, s), C(-1, k(1), T, s)]),
    "put_1x2_spread": _mk("Put spread 1x2 (ratio)", "haussier", "1 put ATM acheté, 2 puts OTM vendus : protection gratuite... jusqu'à un krach.",
                          lambda k, S0, T, s, T2: [P(1, k(0), T, s), P(-2, k(-2), T, s)]),
    "synthetic_covered_call": _mk("Covered call synthétique (short put)", "haussier", "Vendre un put = covered call (parité) sans immobiliser le capital de l'action.",
                                  lambda k, S0, T, s, T2: [P(-1, k(0), T, s)]),
    "short_call_condor": _mk("Short call condor", "long vol", "Inverse du long condor : gagne si le spot sort fortement de la zone.",
                             lambda k, S0, T, s, T2: [C(-1, k(-2), T, s), C(1, k(-1), T, s), C(1, k(1), T, s), C(-1, k(2), T, s)]),
}
CATALOG.update(RARE)
