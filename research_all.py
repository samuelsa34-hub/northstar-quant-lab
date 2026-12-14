"""Run the entire price-only library with a fixed chronological split.
Outputs are descriptive, not selection evidence. Reusing the same holdout across
models introduces selection bias; a future untouched sample is needed.
"""
import argparse,json,hashlib,platform
from pathlib import Path
import numpy as np
import pandas as pd
from quantlab.data import demo,load_csv
from quantlab.agents import evaluate
from quantlab.strategies import REGISTRY
from quantlab.backtest import Config
from quantlab import __version__


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--csv'); p.add_argument('--output',default='results/demo'); p.add_argument('--capital',type=float,default=100000); p.add_argument('--fee',type=float,default=2); p.add_argument('--slippage',type=float,default=5); a=p.parse_args()
    root=Path(a.output); root.mkdir(parents=True,exist_ok=True); data=load_csv(a.csv) if a.csv else demo(); cfg=Config(capital=a.capital,fee_bps=a.fee,slippage_bps=a.slippage)
    metadata={'version':__version__,'python':platform.python_version(),'source':'USER CSV' if a.csv else 'SYNTHETIC, NOT MARKET DATA','hash_of_processed_csv':hashlib.sha256(data.to_csv().encode()).hexdigest(),'first_date':str(data.index[0]),'last_date':str(data.index[-1]),'symbols':list(data.columns),'config':vars(cfg),'holdout_fraction':.3,'warning':'Shared holdout: descriptive only, no claim of investment performance or best strategy.'}
    rows=[]
    for i,name in enumerate(REGISTRY,1):
        report,train,test=evaluate(data,name,cfg); slug=f'{i:02d}_'+name.lower().replace(' ','_').replace('/','_'); test.to_csv(root/f'{slug}_holdout.csv'); rows.append({'strategy':name,**{'train_'+k:v for k,v in report['train'].items()},**{'holdout_'+k:v for k,v in report['holdout'].items()},'flags':'; '.join(report['flags'])}); print(f'{i:02d} {name} complete')
    pd.DataFrame(rows).to_csv(root/'summary.csv',index=False); (root/'metadata.json').write_text(json.dumps(metadata,indent=2)); print(f'Saved {len(rows)} experiments: {root}')

if __name__=='__main__': main()
