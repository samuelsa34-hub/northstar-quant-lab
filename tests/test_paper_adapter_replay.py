from datetime import datetime,timedelta,timezone
import pytest
from northstar.paper_adapter import PaperAdapter,PAPER_BASE
from northstar.option_chain import Quote
from northstar.option_replay import replay_vertical

def test_paper_endpoint():
    calls=[]
    def mock(method,url,headers,body):
        calls.append((method,url,body))
        assert url.startswith(PAPER_BASE+"/")
        if url.endswith("/clock"): return {"is_open":True}
        if url.endswith("/account"): return {"trading_blocked":False,"account_blocked":False,"cash":"1000"}
        if url.endswith("/positions"): return [{"symbol":"SPY","qty":"2"}]
        return {"id":"paper-example"}
    b=PaperAdapter("fake","fake",mock)
    with pytest.raises(PermissionError): b.submit_limit("x","SPY",1,"buy",100)
    assert calls==[]
    with pytest.raises(ValueError): b.submit_limit("x","SPY",11,"buy",100,approved=True)
    assert b.submit_limit("x","SPY",1,"buy",100,approved=True)["id"]=="paper-example"
    assert calls[-1][2]["type"]=="limit"
    with pytest.raises(ValueError): b.submit_limit("y","SPY",3,"sell",100,approved=True)

def test_replay():
    t=datetime(2026,1,1,tzinfo=timezone.utc); e=t+timedelta(days=30)
    a=Quote("L","X",t,e,100,"call",4,5); b=Quote("S","X",t,e,110,"call",2,3)
    first={"action":"enter","at":t,"long":a,"short":b}
    result=replay_vertical([first,{"action":"settle","at":e,"spot":120}])
    assert result["equity"]==pytest.approx(100698.7)
    with pytest.raises(ValueError): replay_vertical([first])
    with pytest.raises(ValueError): replay_vertical([first],capital=10)
