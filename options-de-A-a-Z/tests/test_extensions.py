"""Tests des modules ajoutés : taux, change, dividendes, commodities, marges, backtests, sujets avancés."""
import numpy as np
import pytest

pytest.importorskip("scipy")

from optionslab.black_scholes import bs_price
from optionslab import rates as R, fx as X, dividends as D, commodities as C, margin as M, backtest as B, advanced as A
from optionslab.binomial import crr_price


def test_bachelier_basics_and_parity():
    F, K, T, s = 0.025, 0.03, 2.0, 0.009
    c, p = R.bachelier(F, K, T, s), R.bachelier(F, K, T, s, option="put")
    assert c - p == pytest.approx(F - K, abs=1e-14)            # parité normale
    assert R.bachelier(F, F, T, s) == pytest.approx(s * np.sqrt(T / (2 * np.pi)))
    assert R.bachelier(-0.005, -0.002, 1, 0.006) > 0             # taux négatifs : OK


def test_vol_conversion_roundtrip():
    sn = R.normal_from_black(0.03, 0.03, 1.0, 0.25)
    assert sn == pytest.approx(0.25 * 0.03, rel=0.01)           # ATM : sigma_n ≈ sigma_b F
    assert R.black_from_normal(0.03, 0.035, 1.0, R.normal_from_black(0.03, 0.035, 1.0, 0.25)) == pytest.approx(0.25, abs=1e-6)


def test_cap_floor_parity_and_swaption():
    F = [0.02, 0.022, 0.024, 0.026]; T = [0.25, 0.5, 0.75, 1.0]; tau = [0.25] * 4; df = [np.exp(-0.022 * (t + 0.25)) for t in T]
    cap, _ = R.cap(F, 0.023, T, tau, df, 0.008)
    flo, _ = R.cap(F, 0.023, T, tau, df, 0.008, option="floor")
    swap = sum(t * d * (f - 0.023) for f, t, d in zip(F, tau, df))
    assert cap - flo == pytest.approx(swap, abs=1e-12)          # cap - floor = swap payeur
    A_ = 4.5
    pay, rec = R.swaption(0.03, 0.03, 1, A_, 0.009), R.swaption(0.03, 0.03, 1, A_, 0.009, payer=False)
    assert pay == pytest.approx(rec)


def test_future_rate_option_direction():
    up = R.future_rate_option(96.0, 96.25, 0.5, 0.009, "call")  # call sur future = floor sur taux
    assert up["points"] > 0 and up["value"] == pytest.approx(up["ticks"] * 25)


def test_fx_conventions():
    S, T, rd, rf, s = 1.08, 0.5, 0.045, 0.025, 0.08
    K = X.strike_from_delta(0.25, S, T, rd, rf, s, "call")
    assert X.fx_delta(S, K, T, rd, rf, s, "call") == pytest.approx(0.25, abs=1e-9)
    Kp = X.strike_from_delta(-0.25, S, T, rd, rf, s, "put")
    assert Kp < S < K
    Kpa = X.strike_from_delta(0.25, S, T, rd, rf, s, "call", premium_adjusted=True)
    assert Kpa < K                                               # prime ajustée : strike call plus bas
    Katm = X.atm_dns_strike(S, T, rd, rf, s)
    dc, dp = X.fx_delta(S, Katm, T, rd, rf, s, "call", "forward"), X.fx_delta(S, Katm, T, rd, rf, s, "put", "forward")
    assert dc + dp == pytest.approx(0, abs=1e-12)                # straddle delta-neutre


def test_vanna_volga_reprices_pivots():
    S, T, rd, rf = 1.08, 0.5, 0.045, 0.025
    q = X.smile_from_quotes(0.08, -0.01, 0.003)
    Ks = [X.strike_from_delta(-0.25, S, T, rd, rf, q["put25"], "put"), X.atm_dns_strike(S, T, rd, rf, q["atm"]),
          X.strike_from_delta(0.25, S, T, rd, rf, q["call25"], "call")]
    vols = [q["put25"], q["atm"], q["call25"]]
    for K, v in zip(Ks, vols):
        assert X.vanna_volga_price(S, K, T, rd, rf, Ks, vols)[1] == pytest.approx(v, abs=2e-4)


def test_dividends():
    divs = [(0.25, 2.0), (0.75, 2.0)]
    eu = D.bs_escrowed(100, 100, 1, 0.03, 0.2, divs)
    assert eu < bs_price(100, 100, 1, 0.03, 0.2)
    am = D.crr_discrete_dividends(100, 90, 1, 0.03, 0.2, [(0.5, 8.0)], steps=400)
    eu_tree = D.crr_discrete_dividends(100, 90, 1, 0.03, 0.2, [(0.5, 8.0)], steps=400, american=False)
    assert am["price"] > eu_tree["price"] and am["exercise_times"]  # exercice anticipé avant le gros dividende
    nodiv = D.crr_discrete_dividends(100, 100, 1, 0.03, 0.2, [], steps=400)
    assert nodiv["price"] == pytest.approx(crr_price(100, 100, 1, 0.03, 0.2, steps=400), abs=1e-10)
    C_, P_ = D.bs_escrowed(100, 100, 1, 0.03, 0.2, divs), D.bs_escrowed(100, 100, 1, 0.03, 0.2, divs, "put")
    assert D.implied_dividend(C_, P_, 100, 100, 1, 0.03) == pytest.approx(D.pv_dividends(divs, 0.03, 1), abs=1e-10)


def test_commodities():
    # Kirk avec K = 0 = Margrabe
    from optionslab.exotics import margrabe_exchange
    k = C.kirk_spread(100, 90, 0.0, 1, 0.0, 0.3, 0.25, 0.6)
    assert k == pytest.approx(margrabe_exchange(90, 100, 1, 0.25, 0.3, 0.6), rel=1e-10)
    # Samuelson : vol plus haute quand l'option est proche de l'échéance du future
    assert C.samuelson_vol(0.2, 0.5, 2.0, 0.1, 0.1) > C.samuelson_vol(0.2, 0.5, 2.0, 0.1, 1.0)
    # APO (Lévy) vs Monte-Carlo
    apo, _ = C.apo_levy(80, 80, 1, 0.03, 0.35, n_fix=12)
    rng = np.random.default_rng(0); z = rng.standard_normal((100000, 12)); dt = 1 / 12
    F = 80 * np.exp(np.cumsum(-0.5 * 0.35**2 * dt + 0.35 * np.sqrt(dt) * z, axis=1))
    mc = np.exp(-0.03) * np.maximum(F.mean(1) - 80, 0).mean()
    assert apo == pytest.approx(mc, rel=0.02)


def test_margins():
    pos = [{"kind": "put", "qty": -10, "K": 90, "T": 0.25, "sigma": 0.22, "mult": 10}]
    sp = M.span_scenarios(pos, 100, 0.03)
    assert len(sp["scenarios"]) == 16 and sp["scan_risk"] > 0
    hedged = pos + [{"kind": "put", "qty": 10, "K": 85, "T": 0.25, "sigma": 0.24, "mult": 10}]
    assert M.span_scenarios(hedged, 100, 0.03)["scan_risk"] < sp["scan_risk"]   # le spread réduit la marge
    rets = np.random.default_rng(1).standard_normal(500) * 0.01
    out = M.fhs_margin(pos, 100, 0.03, rets, stress_returns=rets * 3)
    assert out["margin"] >= out["ES_filtered"] > 0


def test_backtests_run():
    mkt = B.simulate_market(n_days=252 * 5, seed=3)
    for s in B.STRATEGIES:
        res = B.run_backtest(mkt, s)
        assert len(res["nav"]) == len(mkt["close"]) and np.all(np.isfinite(res["nav"]))
        B.metrics(res["nav"])
    # le collar a moins de vol que l'indice
    assert B.metrics(B.run_backtest(mkt, "collar")["nav"])["vol"] < B.metrics(B.run_backtest(mkt, "buy_hold")["nav"])["vol"]


def test_advanced():
    cb = A.convertible_tf(100, 5, 0.03, 0.3, 0.03, face=100, ratio=1.0)
    assert cb["price"] >= max(cb["parity"], 0) and cb["price"] >= cb["bond_floor"] - 1e-6 and 0 < cb["delta"] <= 1.01
    # sans risque de crédit et ratio 1 : CB >= action et >= obligation sans risque
    cv = A.cva_option(100, 100, 1, 0.03, 0.2, hazard=0.03, n_paths=4000)
    assert 0 < cv["cva"] < 0.05 * cv["price_riskfree"]
    ss = A.skew_pnl_attribution(100, 95, 100, 0.25, 0.03, 0.2, 0.15, regime="sticky_strike")
    sm = A.skew_pnl_attribution(100, 95, 100, 0.25, 0.03, 0.2, 0.15, regime="sticky_moneyness")
    assert ss["vol_after"] == ss["vol_before"] and sm["vol_after"] < sm["vol_before"]
