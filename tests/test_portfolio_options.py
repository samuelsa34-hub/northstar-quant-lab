from datetime import datetime,timedelta,timezone
import pandas as pd
import numpy as np
import pytest
from northstar.portfolio import cross_sectional_momentum,run_portfolio,benchmark_equal_weight
from northstar.option_chain import Quote,open_vertical,implied_vol
from northstar.options import black_scholes

def panel():
    return pd.DataFrame({"A":[100,101,102,103,104],"B":[100,99,98,97,96]},index=pd.date_range("2020-01-01",periods=5))

def test_portfolio_causal():
    p=panel(); e=p>0; w=cross_sectional_momentum(p,e,1,1)
    pd.testing.assert_frame_equal(w.iloc[:3],cross_sectional_momentum(p.iloc[:3],e.iloc[:3],1,1))
    r=run_portfolio(p,p,w); assert r.market_value.iloc[0]==0 and r.market_value.iloc[1]==0 and r.market_value.iloc[2]>0
    assert (r.cash>=-1e-8).all() and np.allclose(r.equity,r.cash+r.market_value)

def test_panel_missing():
    p=panel(); p.iloc[1,0]=np.nan
    with pytest.raises(ValueError): cross_sectional_momentum(p,p>0,1)

def test_eligibility():
    p=panel(); e=p>0; e["A"]=False
    assert cross_sectional_momentum(p,e,1).sum().sum()==0
    assert len(benchmark_equal_weight(p,p,e))==5

def test_iv():
    price=black_scholes(100,105,1,.03,.24)["price"]
    assert implied_vol(price,100,105,1,.03)==pytest.approx(.24,abs=1e-7)

def quotes():
    now=datetime(2026,1,1,tzinfo=timezone.utc); exp=now+timedelta(days=30)
    return now,Quote("L","X",now,exp,100,"call",4,5),Quote("S","X",now,exp,110,"call",2,3)

def test_vertical():
    now,l,s=quotes(); v=open_vertical(l,s,now)
    assert v.debit==3 and v.settle(120,l.expiry)==pytest.approx(698.7)
    assert v.close(l,s,now)==pytest.approx(-202.6)

def test_stale_and_future():
    now,l,s=quotes()
    with pytest.raises(ValueError): open_vertical(l,s,now+timedelta(seconds=61))
    with pytest.raises(ValueError): open_vertical(l,s,now-timedelta(seconds=1))
