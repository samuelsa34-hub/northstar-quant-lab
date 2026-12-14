import numpy as np
import pandas as pd
import pytest
from quantlab.data import demo,validate
from quantlab.strategies import REGISTRY
from quantlab.backtest import run,Config
from quantlab.risk import metrics,min_variance,portfolio_vol
from quantlab.pricing import *
from quantlab.courses import COURSES,OPTION_COURSES,lesson

@pytest.mark.parametrize('name',REGISTRY)
def test_strategy(name):
    p=demo(420); f=REGISTRY[name]; w=f(p); assert w.shape==p.shape; assert np.isfinite(w).all().all(); assert (w.abs().sum(axis=1)<=1+1e-8).all(); np.testing.assert_allclose(w.iloc[:350],f(p.iloc[:350]),atol=1e-10); result=run(p,w); assert (result.equity>0).all(); assert (result.gross<=1+1e-7).all(); assert lesson(name)

def test_delay():
    p=pd.DataFrame({'A':[100,200,300,450]},index=pd.date_range('2020-01-01',periods=4)); w=p*0+1; f=run(p,w,Config(capital=100,fee_bps=0,slippage_bps=0)); np.testing.assert_allclose(f.equity,[100,100,150,225])

def test_cost():
    p=pd.DataFrame({'A':[100]*4},index=pd.date_range('2020-01-01',periods=4)); w=p*0+1; f=run(p,w,Config(capital=100,fee_bps=100,slippage_bps=0)); assert f.equity.iloc[1]==pytest.approx(100/1.01); assert f.trade_cost.iloc[2]==0

def test_short():
    p=pd.DataFrame({'A':[100,100,110,120]},index=pd.date_range('2020-01-01',periods=4)); f=run(p,p*0-1,Config(capital=100,fee_bps=0,slippage_bps=0,borrow_bps_annual=0)); assert f.equity.iloc[2]==pytest.approx(90); assert f.gross.iloc[2]<=1+1e-8

def test_bsm():
    from math import exp
    c=bsm(100,100,1,.05,.2); p=bsm(100,100,1,.05,.2,'put'); assert c==pytest.approx(10.45058357); assert c-p==pytest.approx(100-100*exp(-.05)); assert implied_vol(c,100,100,1,.05)==pytest.approx(.2); assert binomial(100,100,1,.05,.2)==pytest.approx(c,abs=.01); assert binomial(100,100,1,.05,.2,'put',american=True)>=p

def test_mc():
    mc=monte_carlo(100,100,1,.05,.2); assert abs(mc['price']-bsm(100,100,1,.05,.2))<4*mc['standard_error']

def test_bond():
    b=bond(1000,.05,.05,5); assert b['price']==pytest.approx(1000); assert ytm(b['price'],1000,.05,5)==pytest.approx(.05); assert b['dv01']>0

@pytest.mark.parametrize('name',STRUCTURES)
def test_structure(name):
    legs=build(name,100,1,.04,.2); b=bounds(legs); y=pnl(legs,np.linspace(0,500,501)); assert np.min(y)>=b['min_pnl']-1e-8; assert np.max(y)<=b['max_pnl']+1e-8; assert lesson(name)

def test_box():
    y=pnl(build('Box spread',100,1,.04,.2),[0,90,100,110,200]); assert np.ptp(y)<1e-10

def test_risk():
    c=np.diag([.01,.04]); w=min_variance(c); np.testing.assert_allclose(w,[.8,.2],atol=.01); assert portfolio_vol(w,c)<.1

def test_invalid():
    with pytest.raises(ValueError):validate(pd.DataFrame({'a':[1,-1,2]},index=pd.date_range('2020',periods=3)))
    with pytest.raises(ValueError):Config(max_gross=2)

def test_extra_signals():
    from quantlab.strategies import equity,cross_asset,statarb
    p=demo(420); data=p*0+np.arange(1,p.shape[1]+1); exposure=pd.DataFrame({'intercept':1.,'group':np.arange(p.shape[1])%2},index=p.columns)
    results=[equity.value(p,data),equity.earnings_momentum(p,data),equity.implied_vol_signal(p,p/1000,p/1200),cross_asset.carry(p,data),cross_asset.carry_momentum(p,data),statarb.weighted_regression(p,exposure)]
    for w in results:
        assert np.isfinite(w).all().all(); assert (w.abs().sum(axis=1)<=1+1e-8).all()

def test_all_course_coverage():
    assert len(COURSES)==24 and len(OPTION_COURSES)==25
    assert set(STRUCTURES)==set(OPTION_COURSES)
