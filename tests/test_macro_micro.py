from pathlib import Path
import math
import pandas as pd
import pytest
from research_math.macro_micro import *

def sample():
    return pd.read_csv(Path(__file__).resolve().parents[1]/"examples/macro_events_synthetic.csv")

def test_shocks():
    assert surprise(-25,-50)==25
    assert shock_label(8,-.006)=="restrictive_policy_proxy"
    assert shock_label(5,.004)=="positive_information_proxy"
    assert shock_label(-5,-.004)=="negative_information_proxy"
    assert shock_label(-5,.004)=="accommodative_policy_proxy"
    assert shock_label(0,.004)=="indeterminate"

def test_scores():
    assert standardized_surprise(1.2,1.,.1)==pytest.approx(2)
    assert curve_steepener_pnl(100,2,14)==1200
    assert fx_basis_proxy(1.1,1.1*math.exp(.02),.04,.02,1)==pytest.approx(0,abs=1e-12)
    assert accrual_ratio(120,70,1000)==pytest.approx(.05)
    assert merger_break_even(104,110,80)==pytest.approx(.8)
    assert implied_average_correlation([.5,.5],[.2,.2],math.sqrt(.03))==pytest.approx(.5)
    assert variance_risk_premium(.3,.25)==pytest.approx(.0275)

def test_event_study():
    d,s=event_study(sample())
    assert len(s)==4
    assert d.relative_net.iloc[0]==pytest.approx(.004)

@pytest.mark.parametrize("column,value",[("entry_at","2025-01-08T19:15:00Z"),("consensus_at","2025-01-08T19:01:00Z"),("entry_at","2025-01-08T19:31:00")])
def test_bad_timestamps(column,value):
    f=sample(); f.loc[0,column]=value
    with pytest.raises(ValueError): event_study(f)
