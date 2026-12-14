import numpy as np
import pytest
from research_math import transport,rough,signatures,hawkes,execution,market_making,random_matrix,variance_swap

def test_transport_marginals():
    z=transport.demo()
    assert z["lower"]<=z["upper"]
    for k in ("lower_coupling","upper_coupling"):
        m=z[k]; assert np.allclose(m.sum(1),[.5,.5])
        assert np.allclose(m.sum(0),[.25]*4)
        assert np.allclose(m@np.array([60,90,110,140]),np.array([45,55]))
def test_transport_infeasible():
    with pytest.raises(ValueError): transport.bounds([50,150],[.5,.5],[90,110],[.5,.5],lambda a,b:b-a)
def test_fbm_h():
    for h in (.1,.5):
        x=rough.fbm(h,128,400)
        assert np.all(x[:,0]==0)
        assert abs(rough.estimate_h(x)-h)<.07
def test_signature_shuffle():
    s,A=signatures.signature2([[0,0],[1,2],[3,1]])
    assert np.allclose(A+A.T,np.outer(s,s))
def test_lead_lag_qv():
    x=np.array([1.,2.,-.5,3.])
    assert np.isclose(signatures.quadratic_variation(x),np.sum(np.diff(x)**2))
def test_hawkes_poisson_likelihood():
    assert np.isclose(hawkes.log_likelihood([1,2,3],4,2,0,1),3*np.log(2)-8)
def test_hawkes_stationarity():
    with pytest.raises(ValueError): hawkes.simulate(alpha=1,beta=1)
    a=hawkes.simulate(horizon=30,seed=99); b=hawkes.simulate(horizon=30,seed=99)
    assert np.array_equal(a,b) and np.all(np.diff(a)>0)
def test_execution_twap():
    x=execution.schedule(risk_aversion=0)
    assert np.allclose(x["trades"],500)
def test_execution_tradeoff():
    a=execution.schedule(risk_aversion=0); b=execution.schedule(risk_aversion=.001)
    assert np.isclose(b["trades"].sum(),10000)
    assert np.all(b["trades"]>=0)
    assert b["impact"]>=a["impact"] and b["variance"]<=a["variance"]
def test_inventory_quotes():
    b0,a0=market_making.quotes(100,0,.1,2,1,1.5)
    b1,a1=market_making.quotes(100,5,.1,2,1,1.5)
    assert b0<a0 and b1<b0 and a1<a0
def test_inventory_limit():
    z=market_making.simulate(limit=3)
    assert max(abs(z["inventory"]))<=3
    assert np.isfinite(z["marked_pnl"]).all()
def test_clean_corr():
    z=random_matrix.clean(np.random.default_rng(42).normal(size=(100,20)))
    C=z["clean"]; assert np.allclose(np.diag(C),1)
    assert np.min(np.linalg.eigvalsh(C))>0
    assert np.isclose(random_matrix.minvar(C).sum(),1)
def test_variance_replication():
    result=variance_swap.demo()
    assert abs(result[-1]["implied_variance"]-.25**2)<1e-5
    assert abs(result[-1]["implied_variance"]-.25**2)<abs(result[0]["implied_variance"]-.25**2)
