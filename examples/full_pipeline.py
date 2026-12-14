"""End-to-end offline demonstration. No market data, no calls to an LLM or broker."""
import asyncio,json,tempfile
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd
from northstar.data import synthetic
from northstar.portfolio import cross_sectional_momentum,run_portfolio,benchmark_equal_weight
from northstar.research import fingerprint,stress_costs
from northstar.strategies import trend
from northstar.orchestrator import Evidence,orchestrate
from northstar.propfirm import Rules,PropGate
from northstar.ledger import PaperLedger
from northstar.readiness import preflight

async def main():
    bars={s:synthetic(400,seed) for s,seed in [("SYN_A",42),("SYN_B",43),("SYN_C",44)]}
    o=pd.DataFrame({s:d.open for s,d in bars.items()}); c=pd.DataFrame({s:d.close for s,d in bars.items()})
    e=c>0; weights=cross_sectional_momentum(c,e)
    result=run_portfolio(o,c,weights); base=benchmark_equal_weight(o,c,e)
    metrics={"return":float(result.equity.iloc[-1]/100000-1),"benchmark_return":float(base.equity.iloc[-1]/100000-1)}
    evidence=Evidence("demo","0000000",fingerprint(c),metrics,("synthetic data","placeholder code commit","mock reviews"))
    async def reviewer(role,prompt):
        return json.dumps({"decision":"abstain","rationale":"offline demonstration, no LLM","limitations":["not validated"]})
    review=await orchestrate(evidence,reviewer)
    now=datetime(2026,1,1,15,tzinfo=timezone.utc); gate=PropGate(Rules(100000.))
    with tempfile.TemporaryDirectory() as tmp:
        ledger=PaperLedger(Path(tmp)/"paper.db")
        # Independent simulation of one paper fill; NOT an approved strategy signal.
        fill=ledger.submit("demo-1","SYN_A",1,99,100,now,now)
        state=ledger.snapshot(); ledger.close()
    print(json.dumps({"data":"synthetic only","portfolio":metrics,"stress":stress_costs(bars["SYN_A"],trend(bars["SYN_A"])),"review":review,"independent_paper_demo":{"risk_snapshot":gate.observe(now,100000,100),"fill":fill,"state":state},"preflight":preflight({})},indent=2))
if __name__=="__main__": asyncio.run(main())
