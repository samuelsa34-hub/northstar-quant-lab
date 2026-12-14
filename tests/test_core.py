import numpy as np
import pandas as pd
import pytest
from northstar.data import synthetic,validate
from northstar.strategies import REGISTRY
from northstar.backtest import Config,run,metrics
from northstar.risk import RiskGate,Limits
from northstar.validation import walk_forward,block_bootstrap
from northstar.options import black_scholes,vertical_payoff
from northstar.paper import PaperBroker,Order

@pytest.mark.parametrize('name',REGISTRY)
def test_causality(name):
    d=synthetic(300); s=REGISTRY[name]; pd.testing.assert_series_equal(s(d).iloc[:180],s(d.iloc[:180]))

def test_next_open_and_cost():
    d=synthetic(5); s=pd.Series(1.,index=d.index); result=run(d,s)
    assert result.quantity.iloc[0]==0 and result.quantity.iloc[1]>0
    assert result.cost.iloc[1]>0 and (result.cash>=-1e-8).all()

def test_no_trade():
    d=synthetic(10); r=run(d,pd.Series(0.,index=d.index)); assert (r.equity==100000).all(); assert metrics(r,100000)['sharpe'] is None

def test_bad_data():
    d=synthetic(10); d.iloc[0,0]=-1
    with pytest.raises(ValueError): validate(d)

def test_invalid_signal():
    d=synthetic(10)
    with pytest.raises(ValueError): run(d,pd.Series(2.,index=d.index))

def test_risk_latch():
    g=RiskGate(100,Limits(.25,.02,.05)); assert g.target(1,100,100)==.25
    assert g.target(1,97,100)==0 and not g.halted
    assert g.target(1,94,97)==0 and g.halted and g.target(1,110,94)==0

def test_walkforward():
    f=walk_forward(synthetic(400),REGISTRY['trend'],train=100,test=50); assert len(f)==6 and f[0]['end']<f[1]['start']

def test_bootstrap():
    assert block_bootstrap(np.zeros(50),100)['drawdown_p95']==0

def test_parity():
    c=black_scholes(100,100,1,.05,.2)['price']; p=black_scholes(100,100,1,.05,.2,'put')['price']; assert c-p==pytest.approx(100-100*np.exp(-.05))

def test_spread():
    assert vertical_payoff(120,100,110,3)==700 and vertical_payoff(90,100,110,3)==-300

def test_paper_idempotency():
    b=PaperBroker(); o=Order('x','SPY',2); a=b.submit(o,99,100); cash=b.cash
    assert b.submit(o,100,101)==a and b.cash==cash
    with pytest.raises(ValueError): b.submit(Order('x','SPY',3),99,100)
    with pytest.raises(ValueError): b.submit(Order('y','SPY',-3),99,100)

def test_drawdown_initial_capital():
    d=synthetic(2); r=run(d,pd.Series(0.,index=d.index)); r.loc[r.index[0],'equity']=90000; assert metrics(r,100000)['max_drawdown']==pytest.approx(.1)
