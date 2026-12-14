from dataclasses import replace
import asyncio
from northstar.multiagent.cli import demo_case
from northstar.multiagent.policy import screen
from northstar.multiagent.dashboard import render
from northstar.multiagent.engine import run_desk
from northstar.multiagent.store import Store
from northstar.multiagent.providers import MockProvider
from northstar.multiagent.roles import ROLES

def test_policy_blocks_and_passes():
    c=demo_case()
    assert not screen(c)["passed"]
    ok=replace(c,synthetic=False,code_commit="abcdef1",metrics={"max_drawdown":.03,"sharpe":1.5,"trades":100})
    assert screen(ok)["passed"]
    assert not screen(replace(ok,metrics={"sharpe":3}))["passed"]

def test_dashboard_escapes(tmp_path):
    s=Store(tmp_path/"db")
    r=asyncio.run(run_desk(demo_case(),s,{r.name:MockProvider() for r in ROLES}))
    assert not r["screening"]["passed"]
    r["reviews"][0]["review"]["rationale"]="<script>alert(1)</script>"
    out=render(r)
    assert "<script>" not in out and "&lt;script&gt;" in out and "NORTHSTAR" in out
    s.close()
