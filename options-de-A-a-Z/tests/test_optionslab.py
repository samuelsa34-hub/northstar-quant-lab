"""Tests : chaque test vérifie une PROPRIÉTÉ financière, pas juste un chiffre.
Lancer : python -m pytest -q
"""
import numpy as np
import pytest

pytest.importorskip("scipy")

from optionslab.black_scholes import bs_price, put_call_parity_gap, black76_price
from optionslab import greeks as G
from optionslab.implied_vol import implied_vol
from optionslab.binomial import crr_price, trinomial_price, one_step_replication
from optionslab.monte_carlo import mc_european, mc_asian_arithmetic, geometric_asian_price, lsm_american
from optionslab.finite_difference import crank_nicolson
from optionslab.strategies import CATALOG
from optionslab import exotics as X
from optionslab.models import merton_jump_price, heston_price, sabr_implied_vol
from optionslab.vol_derivatives import variance_swap_strike
from optionslab.hedging import hedge_pnl_distribution
from optionslab.risk import Book, Position
from optionslab.volatility import svi_raw, svi_fit, svi_butterfly_density

P = dict(S=100.0, K=100.0, T=1.0, r=0.05, sigma=0.2)


def test_hull_reference_value():
    # Exemple classique : S=42, K=40, r=10 %, sigma=20 %, T=0.5 -> C=4.76, P=0.81
    assert bs_price(42, 40, 0.5, 0.1, 0.2) == pytest.approx(4.76, abs=5e-3)
    assert bs_price(42, 40, 0.5, 0.1, 0.2, option="put") == pytest.approx(0.81, abs=5e-3)


def test_put_call_parity():
    c = bs_price(**P, q=0.02); p = bs_price(**P, q=0.02, option="put")
    assert abs(put_call_parity_gap(c, p, P["S"], P["K"], P["T"], P["r"], 0.02)) < 1e-10


@pytest.mark.parametrize("opt", ["call", "put"])
def test_greeks_vs_finite_differences(opt):
    pr = lambda S, sigma, T, r: bs_price(S, 105, T, r, sigma, 0.01, opt)
    num = G.numerical_greeks(pr, 100.0, 0.25, 0.75, 0.03, h_t=1e-5)
    assert G.delta(100, 105, 0.75, 0.03, 0.25, 0.01, opt) == pytest.approx(num["delta"], rel=1e-5)
    assert G.gamma(100, 105, 0.75, 0.03, 0.25, 0.01) == pytest.approx(num["gamma"], rel=1e-3)
    assert G.vega(100, 105, 0.75, 0.03, 0.25, 0.01) == pytest.approx(num["vega"], rel=1e-5)
    assert G.theta(100, 105, 0.75, 0.03, 0.25, 0.01, opt) == pytest.approx(num["theta"], rel=1e-3)
    assert G.rho(100, 105, 0.75, 0.03, 0.25, 0.01, opt) == pytest.approx(num["rho"], rel=1e-5)


def test_second_order_greeks():
    h = 1e-4
    va = (G.delta(100, 110, 0.5, 0.02, 0.3 + h) - G.delta(100, 110, 0.5, 0.02, 0.3 - h)) / (2 * h) / 100
    assert G.vanna(100, 110, 0.5, 0.02, 0.3) == pytest.approx(va, rel=1e-5)
    vo = (G.vega(100, 110, 0.5, 0.02, 0.3 + h) - G.vega(100, 110, 0.5, 0.02, 0.3 - h)) / (2 * h) / 100
    assert G.volga(100, 110, 0.5, 0.02, 0.3) == pytest.approx(vo, rel=1e-5)
    ch = (G.delta(100, 110, 0.5 - 1e-5, 0.02, 0.3, 0.01) - G.delta(100, 110, 0.5 + 1e-5, 0.02, 0.3, 0.01)) / 2e-5 / 365
    assert G.charm(100, 110, 0.5, 0.02, 0.3, 0.01) == pytest.approx(ch, rel=1e-4)


def test_bs_pde_theta_gamma_identity():
    # Theta + (r-q) S Delta + 1/2 sigma^2 S^2 Gamma = r V   (EDP de Black-Scholes)
    S, K, T, r, s, q = 100, 95, 0.4, 0.04, 0.3, 0.01
    lhs = (G.theta(S, K, T, r, s, q, scaled=False) + (r - q) * S * G.delta(S, K, T, r, s, q)
           + 0.5 * s**2 * S**2 * G.gamma(S, K, T, r, s, q))
    assert lhs == pytest.approx(r * bs_price(S, K, T, r, s, q), rel=1e-10)


@pytest.mark.parametrize("K,opt", [(80, "call"), (100, "put"), (130, "call")])
def test_implied_vol_roundtrip(K, opt):
    price = bs_price(100, K, 0.5, 0.03, 0.37, 0.01, opt)
    assert implied_vol(price, 100, K, 0.5, 0.03, 0.01, opt) == pytest.approx(0.37, abs=1e-8)


def test_binomial_converges_and_american_put_premium():
    eu = bs_price(**P, option="put")
    assert crr_price(**P, steps=2000, option="put") == pytest.approx(eu, abs=2e-3)
    am = crr_price(**P, steps=2000, option="put", american=True)
    assert am > eu  # prime d'exercice anticipé
    assert trinomial_price(**P, steps=800, option="put", american=True) == pytest.approx(am, abs=5e-3)
    # Call américain sans dividende = européen (jamais exercé tôt)
    assert crr_price(**P, steps=1000, american=True) == pytest.approx(crr_price(**P, steps=1000), abs=1e-10)


def test_one_step_replication():
    res = one_step_replication(100, 100, 1.1, 0.9, 0.05, 1.0)
    assert res["price"] == pytest.approx(res["price_via_p"], abs=1e-12)


def test_crank_nicolson():
    assert crank_nicolson(100, 100, 1, 0.05, 0.2) == pytest.approx(bs_price(**P), abs=5e-3)
    am = crr_price(**P, steps=2000, option="put", american=True)
    assert crank_nicolson(100, 100, 1, 0.05, 0.2, option="put", american=True) == pytest.approx(am, abs=5e-3)


def test_monte_carlo():
    px, se = mc_european(100, 100, 1, 0.05, 0.2)
    assert abs(px - bs_price(**P)) < 4 * se + 1e-3
    a, se = mc_asian_arithmetic(100, 100, 1, 0.05, 0.2, n_fix=50, n_paths=40000)
    g = geometric_asian_price(100, 100, 1, 0.05, 0.2, n_fix=50)
    assert a > g  # moyenne arithmétique >= géométrique
    am = crr_price(**P, steps=1000, option="put", american=True)
    assert lsm_american(100, 100, 1, 0.05, 0.2, n_paths=40000) == pytest.approx(am, abs=0.08)


def test_strategies_catalog():
    assert len(CATALOG) >= 55
    for name, f in CATALOG.items():
        s = f()
        s.summary()
    box = CATALOG["long_box"](S0=100, w=0.1, T=1, r=0.05)
    # Box = zéro-coupon de nominal K2 - K1 = 20
    assert box.premium == pytest.approx(20 * np.exp(-0.05), abs=1e-8)
    conv = CATALOG["conversion"](S0=100, T=1, r=0.05)
    assert conv.premium == pytest.approx(100 * np.exp(-0.05), abs=1e-8)
    st = CATALOG["long_straddle"](S0=100, T=0.25, r=0.0, sigma=0.2)
    be = st.breakevens()
    assert be[0] == pytest.approx(100 - st.premium, abs=1e-2) and be[1] == pytest.approx(100 + st.premium, abs=1e-2)


def test_barriers():
    v = bs_price(100, 100, 1, 0.05, 0.25, 0.01)
    for typ, H in [("down", 90), ("up", 115)]:
        kin = X.barrier_price(100, 100, H, 1, 0.05, 0.25, 0.01, "call", f"{typ}-and-in")
        kout = X.barrier_price(100, 100, H, 1, 0.05, 0.25, 0.01, "call", f"{typ}-and-out")
        assert kin + kout == pytest.approx(v, abs=1e-10)
    for opt, typ, H, K in [("call", "down-and-out", 90, 100), ("put", "down-and-in", 80, 100),
                           ("put", "up-and-out", 120, 100), ("call", "up-and-out", 130, 100),
                           ("call", "down-and-in", 95, 90), ("put", "up-and-in", 105, 110)]:
        # barrière discrète (MC, H) ≈ barrière continue décalée vers l'extérieur (formule, Hs)
        Hs = X.bgk_shift(H, 0.25, 1 / 500, up=typ.startswith("up"))
        cf = X.barrier_price(100, K, Hs, 1, 0.05, 0.25, 0.0, opt, typ)
        mc = X.mc_barrier(100, K, H, 1, 0.05, 0.25, 0.0, opt, typ, steps=500, n_paths=60000)
        assert mc == pytest.approx(cf, abs=0.12), (opt, typ)


def test_digital_and_lookback():
    c = bs_price(100, 100, 1, 0.05, 0.2)
    assert X.digital_asset(100, 100, 1, 0.05, 0.2) - 100 * X.digital_cash(100, 100, 1, 0.05, 0.2) == pytest.approx(c)
    from optionslab.monte_carlo import gbm_paths
    p = gbm_paths(100, 1, 0.05, 0.2, 0.0, 1000, 40000, True, 1)
    mc_lc = np.exp(-0.05) * (p[:, -1] - p.min(1)).mean()
    mc_lp = np.exp(-0.05) * (p.max(1) - p[:, -1]).mean()
    # écart dû à l'observation discrète (le min discret est plus haut que le continu)
    assert X.lookback_floating_call(100, 1, 0.05, 0.2) == pytest.approx(mc_lc, rel=0.04)
    assert X.lookback_floating_put(100, 1, 0.05, 0.2) == pytest.approx(mc_lp, rel=0.04)


def test_margrabe_quanto_chooser():
    # Margrabe avec S1 = K déterministe (sigma1=0) ~ call avec r=q
    assert X.margrabe_exchange(100, 100, 1, 1e-8, 0.2, 0.0) == pytest.approx(bs_price(100, 100, 1, 0, 0.2), rel=1e-6)
    assert X.quanto_price(100, 100, 1, 0.03, 0.03, 0.2, 0.1, 0.0) == pytest.approx(bs_price(100, 100, 1, 0.03, 0.2), rel=1e-10)
    ch = X.chooser_simple(100, 100, 1, 0.5, 0.05, 0.2)
    assert bs_price(**P) < ch < bs_price(**P) + bs_price(**P, option="put")


def test_models():
    # Merton sans saut = BS
    assert merton_jump_price(100, 100, 1, 0.05, 0.2, 0.0, 0.0, 0.1) == pytest.approx(bs_price(**P), rel=1e-10)
    # Heston avec vol de vol ~ 0 et v0 = theta = 0.04 -> BS vol 20 %
    assert heston_price(100, 100, 1, 0.05, 0.04, 2.0, 0.04, 1e-4, 0.0) == pytest.approx(bs_price(**P), abs=1e-3)
    # SABR beta=1, nu~0 -> vol plate alpha
    assert sabr_implied_vol(100, 120, 1, 0.2, 1.0, 0.0, 1e-6) == pytest.approx(0.2, rel=1e-4)
    # Merton vs MC
    rng = np.random.default_rng(0); n = 400000; lam, mj, sj = 0.5, -0.1, 0.15
    k = np.exp(mj + 0.5 * sj**2) - 1
    Nj = rng.poisson(lam, n); J = mj * Nj + sj * np.sqrt(Nj) * rng.standard_normal(n)
    ST = 100 * np.exp((0.05 - lam * k - 0.02) + 0.2 * rng.standard_normal(n) + J)
    mc = np.exp(-0.05) * np.maximum(ST - 100, 0).mean()
    assert merton_jump_price(100, 100, 1, 0.05, 0.2, lam, mj, sj) == pytest.approx(mc, rel=0.01)


def test_variance_swap_flat_smile():
    k = variance_swap_strike(100, 1, 0.03, 0.0, lambda K: 0.25)
    assert k == pytest.approx(0.25, abs=2e-3)
    k_skew = variance_swap_strike(100, 1, 0.03, 0.0, lambda K: 0.25 - 0.1 * np.log(K / 103))
    assert k_skew > 0.25  # le skew renchérit le var swap


def test_delta_hedge_pnl_sign():
    fair = hedge_pnl_distribution(n_sims=300, sigma_implied=0.2, sigma_realized=0.2, n_rebal=100)
    rich = hedge_pnl_distribution(n_sims=300, sigma_implied=0.2, sigma_realized=0.3, n_rebal=100)
    assert abs(fair["mean"]) < 0.25
    assert rich["mean"] > 1.0  # long gamma gagne si vol réalisée > vol implicite


def test_book_and_explain():
    b = Book([Position("call", 10, 100, 0.5, 0.2), Position("put", -5, 95, 0.5, 0.25),
              Position("stock", -400)], S=100)
    ex = b.pnl_explain(101, 0.005, 1)
    assert abs(ex["inexpliqué"]) < 0.05 * max(1, abs(ex["réel (full reval)"]))
    M, *_ = b.scenario_matrix()
    assert M.shape == (4, 7)


def test_svi():
    k = np.linspace(-0.5, 0.5, 21)
    true = (0.02, 0.1, -0.6, 0.05, 0.15)
    p = svi_fit(k, svi_raw(k, *true))
    assert np.allclose(svi_raw(k, *p.values()), svi_raw(k, *true), atol=1e-5)
    assert np.all(svi_butterfly_density(k, *true) > 0)
