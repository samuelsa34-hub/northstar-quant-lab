import asyncio,json
from datetime import datetime,timedelta,timezone
import pandas as pd
import numpy as np
import pytest
from northstar.data import synthetic
from northstar.strategies import REGISTRY
from northstar.research import fingerprint,Experiment,purged_splits,nested_search,stress_costs,shrink_covariance,inverse_volatility
from northstar.orchestrator import Evidence,orchestrate
from northstar.propfirm import Rules,PropGate
from northstar.ledger import PaperLedger
from northstar.readiness import preflight,REQUIRED

def test_hash_and_split():
    d=synthetic(300); h=fingerprint(d); d.iloc[0,0]+=1
    assert h!=fingerprint(d)
    e=Experiment("a","trend",h,"abc1234",{},"2025-01-01")
    assert len(e.digest())==64
    for tr,te in purged_splits(300,100,30,3,5): assert te[0]-tr[-1]==9

def test_nested_and_stress():
    d=synthetic(400)
    out=nested_search(d,{"momentum":REGISTRY["momentum"],"trend":REGISTRY["trend"]},200,50,100,50)
    assert out and all(x["selected"] in ("momentum","trend") for x in out)
    assert len(stress_costs(d,REGISTRY["trend"](d)))==4

def test_allocation():
    r=pd.DataFrame({"A":[.01,.02,-.01],"B":[.02,-.03,.01]})
    assert np.linalg.eigvalsh(shrink_covariance(r)).min()>=-1e-10
    assert inverse_volatility(r).sum()==pytest.approx(.8)

def evidence():
    return Evidence("x","abc1234","a"*64,{"sharpe":1.},("synthetic",))

def test_agents():
    async def good(role,prompt): return json.dumps({"decision":"pass","rationale":"test","limitations":[]})
    r=asyncio.run(orchestrate(evidence(),good)); assert len(r["trace"])==8 and r["status"]=="human_review_required" and not r["live_authorized"]
    assert asyncio.run(orchestrate(evidence(),good,max_calls=2))["status"]=="blocked"

def test_agents_fail_closed():
    async def bad(role,prompt): return "buy now"
    assert asyncio.run(orchestrate(evidence(),bad))["status"]=="blocked"

def test_prop():
    g=PropGate(Rules(100000.)); t=datetime(2026,1,1,15,tzinfo=timezone.utc)
    assert g.observe(t,100000,1000)=="ok"
    assert g.observe(t+timedelta(hours=1),98000,0)=="daily_stop"
    assert g.observe(t+timedelta(days=1),99000,0)=="ok"
    assert g.observe(t+timedelta(days=1,hours=1),94000,0)=="total_stop"
    assert g.observe(t+timedelta(days=2),110000,0)=="total_stop"

def test_ledger_restart(tmp_path):
    p=tmp_path/"paper.db"; t=datetime(2026,1,1,tzinfo=timezone.utc)
    b=PaperLedger(p); f=b.submit("a","SPY",2,99,100,t,t); s=b.snapshot(); b.close()
    b=PaperLedger(p); assert b.submit("a","SPY",2,0,0,t,t)==f and b.snapshot()==s
    with pytest.raises(ValueError): b.submit("a","SPY",3,99,100,t,t)
    with pytest.raises(ValueError): b.submit("b","SPY",1,99,100,t,t+timedelta(seconds=6))
    assert not b.reconcile(0,{})
    b.close(); b=PaperLedger(p)
    with pytest.raises(ValueError): b.submit("c","SPY",1,99,100,t,t)
    b.close()

def test_preflight():
    assert preflight({})["status"]=="incomplete"
    assert preflight({k:"evidence" for k in REQUIRED})["live_enabled"] is False
