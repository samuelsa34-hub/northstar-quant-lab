"""Create a research dossier from a local CSV, using only deterministic calculations.
CSV provenance must be verified separately; default output deliberately synthetic/unverified.
"""
import argparse,json,re
from pathlib import Path
from dataclasses import asdict
from northstar.data import load_csv
from northstar.backtest import run,metrics,Config
from northstar.strategies import REGISTRY
from northstar.research import fingerprint
from .contracts import Case

def from_csv(path,strategy,case_id,commit,hypothesis):
    d=load_csv(path);cfg=Config()
    out=run(d,REGISTRY[strategy](d),cfg)
    m={k:v for k,v in metrics(out,cfg.capital).items() if v is not None}
    return Case(case_id,hypothesis,strategy,fingerprint(d),commit,m,("local CSV; data provenance unverified","single asset, long/cash","no independent holdout","marked synthetic/unverified to prevent promotion"),True).validate()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True);p.add_argument("--strategy",choices=REGISTRY,required=True);p.add_argument("--case-id",required=True);p.add_argument("--commit",required=True);p.add_argument("--hypothesis",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    c=from_csv(a.csv,a.strategy,a.case_id,a.commit,a.hypothesis)
    dest=Path(a.out);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(asdict(c),indent=2,ensure_ascii=False),encoding="utf-8")
    print(dest)
if __name__=="__main__":main()
