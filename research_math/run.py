"""Reproduce the eight synthetic research experiments; JSON output."""
import argparse
import json
from pathlib import Path
import numpy as np
from . import transport,rough,signatures,hawkes,execution,market_making,random_matrix,variance_swap

EXPERIMENTS = {
    "Martingale optimal transport":transport.demo,
    "Rough volatility":rough.demo,
    "Path signatures":signatures.demo,
    "Hawkes processes":hawkes.demo,
    "Optimal execution":execution.demo,
    "Market making":market_making.demo,
    "Random matrix theory":random_matrix.demo,
    "Variance swap":variance_swap.demo,
}
def serialize(x):
    if isinstance(x,np.ndarray): return x.tolist()
    if isinstance(x,np.generic): return x.item()
    raise TypeError(type(x).__name__)
def main():
    p=argparse.ArgumentParser(); p.add_argument("--output",default="research_results.json")
    args=p.parse_args()
    result={"data":"synthetic only","experiments":{k:f() for k,f in EXPERIMENTS.items()}}
    s=json.dumps(result,default=serialize,indent=2,allow_nan=False)
    Path(args.output).write_text(s+"\n",encoding="utf-8")
    print(s)
if __name__=="__main__":main()
