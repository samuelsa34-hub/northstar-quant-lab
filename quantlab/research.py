"""Frozen chronological holdout with historical warmup; no optimization on test segment."""
from .backtest import run,Config
from .risk import metrics

def holdout(prices,strategy,fraction=.7,config=Config(),**kwargs):
    if not .2<=fraction<=.9: raise ValueError('Invalid split')
    cut=int(len(prices)*fraction); targets=strategy(prices,**kwargs)
    train=run(prices.iloc[:cut],targets.iloc[:cut],config)
    test=run(prices.iloc[cut:],targets.iloc[cut:],config)
    return train,test,metrics(train),metrics(test)

def cost_sensitivity(prices,targets,levels=(0,5,10,25),capital=100000):
    return {bps:metrics(run(prices,targets,Config(capital=capital,fee_bps=0,slippage_bps=bps))) for bps in levels}
