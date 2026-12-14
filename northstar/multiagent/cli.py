"""Offline by default; remote data transmission requires explicit CLI opt-in."""
import argparse,asyncio,json,os
from pathlib import Path
from .contracts import Case
from .providers import provider_from_name
from .roles import ROLES
from .engine import run_desk
from .store import Store
from .budget import Limits

def demo_case():
    from northstar.data import synthetic
    from northstar.strategies import trend
    from northstar.backtest import run,metrics
    from northstar.research import fingerprint
    d=synthetic(400); m=metrics(run(d,trend(d)),100000.)
    return Case("demo","A causal trend signal may capture persistence.","trend",fingerprint(d),"0000000",{k:v for k,v in m.items() if v is not None},("synthetic data","placeholder code commit","no market validation"),True)

def load_case(path):
    raw=json.loads(Path(path).read_text(encoding="utf-8"))
    raw["limitations"]=tuple(raw["limitations"])
    return Case(**raw).validate()

def load_routes(path,allow_remote):
    config=json.loads(Path(path).read_text(encoding="utf-8")) if path else {r.name:{"provider":"mock"} for r in ROLES}
    if set(config)!={r.name for r in ROLES}:raise ValueError("config must route all eight roles")
    for item in config.values():
        if not isinstance(item,dict) or not set(item)<={"provider","model"} or item.get("provider") not in ("mock","openai","anthropic"):raise ValueError("route")
        if item["provider"]!="mock" and not allow_remote:raise PermissionError("use --allow-remote to transmit evidence")
    cache={};out={}
    for role,item in config.items():
        key=(item["provider"],item.get("model"))
        if key not in cache:cache[key]=provider_from_name(*key)
        out[role]=cache[key]
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--db",default="outputs/agents.sqlite3")
    sub=p.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run");r.add_argument("--case");r.add_argument("--routes");r.add_argument("--allow-remote",action="store_true");r.add_argument("--max-calls",type=int,default=8);r.add_argument("--max-output-tokens",type=int,default=8192);r.add_argument("--per-call",type=int,default=1024);r.add_argument("--timeout",type=float,default=30);r.add_argument("--parallel",type=int,default=3);r.add_argument("--out")
    sub.add_parser("list")
    for cmd in ("report","verify"):
        x=sub.add_parser(cmd);x.add_argument("run_id")
    a=p.parse_args();Path(a.db).parent.mkdir(parents=True,exist_ok=True);s=Store(a.db)
    try:
        if a.cmd=="run":
            case=load_case(a.case) if a.case else demo_case()
            routes=load_routes(a.routes,a.allow_remote)
            report=asyncio.run(run_desk(case,s,routes,Limits(calls=a.max_calls,output_tokens=a.max_output_tokens,per_call=a.per_call,timeout=a.timeout,parallel=a.parallel),allow_remote=a.allow_remote))
            if a.out:
                dest=Path(a.out);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        elif a.cmd=="list": report=s.list()
        elif a.cmd=="report":report=s.report(a.run_id)
        else:report={"run_id":a.run_id,"valid_event_chain":s.verify(a.run_id)}
        print(json.dumps(report,indent=2,ensure_ascii=False))
    finally:s.close()
if __name__=="__main__":main()
