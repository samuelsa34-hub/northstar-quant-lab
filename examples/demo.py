import argparse,json
from northstar.data import synthetic,load_csv
from northstar.strategies import REGISTRY
from northstar.backtest import run,metrics,Config
from northstar.validation import walk_forward,block_bootstrap

def main():
    p=argparse.ArgumentParser(); p.add_argument('--csv'); p.add_argument('--strategy',choices=REGISTRY,default='trend'); args=p.parse_args()
    d=load_csv(args.csv) if args.csv else synthetic(); strategy=REGISTRY[args.strategy]; cfg=Config(); result=run(d,strategy(d),cfg)
    print(json.dumps({'data':'USER_CSV_UNVERIFIED' if args.csv else 'SYNTHETIC_NOT_MARKET_EVIDENCE','strategy':args.strategy,'metrics':metrics(result,cfg.capital),'walk_forward':walk_forward(d,strategy,cfg=cfg),'bootstrap':block_bootstrap(result.equity.pct_change().dropna())},indent=2))
if __name__=='__main__': main()
