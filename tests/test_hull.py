import numpy as np
import pytest
from quantlab.pricing import *

@pytest.mark.parametrize('kind',['call','put'])
def test_black76_equivalence(kind):
    F=100*np.exp(.03)
    assert black76(F,100,1,.04,.2,kind)==pytest.approx(bsm(100,100,1,.04,.2,kind,.01))

def test_normal_parity():
    assert bachelier(-1,2,1,.03,4)-bachelier(-1,2,1,.03,4,'put')==pytest.approx(-3*np.exp(-.03))

def test_digital():
    assert cash_digital(100,100,1,.03,.2)+cash_digital(100,100,1,.03,.2,'put')==pytest.approx(np.exp(-.03))

@pytest.mark.parametrize('product',['asian','up-and-out','down-and-out','lookback'])
def test_exotic(product):
    x=exotic_mc(100,100,1,.03,.2,product=product,barrier=120 if product=='up-and-out' else 80,paths=3000)
    assert x['price']>=0 and x['standard_error']>=0
    if product=='up-and-out': assert x['price']<bsm(100,100,1,.03,.2)

def test_knockout_at_inception():
    assert exotic_mc(100,100,1,.03,.2,product='up-and-out',barrier=100,paths=100)['price']==0

def test_surface():
    k=[90,100,110]; t=[.5,1.]; p=[[bsm(100,x,y,.03,.2) for x in k] for y in t]; np.testing.assert_allclose(iv_surface(100,k,t,p,.03),.2,atol=1e-8)

def test_stress():
    x=option_stress(100,100,1,.03,.2); assert x[1,2]==0 and x[1,0]<0<x[1,-1]

def test_curve():
    par=np.array([.03,.035,.04,.045]); d=bootstrap_par(par)
    for i,c in enumerate(par): assert swap_rate(d[:i+1],np.ones(i+1))==pytest.approx(c)
    assert payer_swap_pv(1e6,par[-1],d)==pytest.approx(0,abs=1e-8)
    assert swap_dv01(1e6,par[-1],par)>0
    np.testing.assert_allclose(np.exp(-zero_rates(d)*np.arange(1,5)),d)

def test_swaption():
    assert black_swaption(1e6,.04,.04,1,.03,.2,4)==pytest.approx(4e6*black76(.04,.04,1,0,.2))

def test_cds():
    s=cds_spread(5,.03,.02); assert hazard_from_spread(s,5,.03)==pytest.approx(.02); assert cds_legs(1,5,.03,.02)['survival']==pytest.approx(np.exp(-.1))

def test_hedge():
    a=delta_hedge(100,100,1,.03,.2,steps=12,paths=10000); b=delta_hedge(100,100,1,.03,.2,steps=252,paths=10000); c=delta_hedge(100,100,1,.03,.2,steps=252,paths=10000,fee_bps=5)
    assert b.std()<a.std(); assert abs(b.mean())<.05; assert c.mean()<b.mean(); assert hedge_summary(b)['std']>0
