"""Deterministic research roles, not LLMs and not live execution agents."""
from .strategies import REGISTRY
from .research import holdout
from .backtest import Config
from .data import validate

def evaluate(prices,name,config=Config()):
    data=validate(prices) # Data role
    train,test,mt,mv=holdout(data,REGISTRY[name],config=config) # Research + backtest roles
    flags=[] # Risk role
    if mv['Max drawdown']<-.20: flags.append('Holdout drawdown exceeds illustrative 20% threshold')
    if mv['Sharpe']!=mv['Sharpe'] or mv['Sharpe']<=0: flags.append('Nonpositive or undefined holdout Sharpe')
    return {'train':mt,'holdout':mv,'flags':flags,'status':'RESEARCH_ONLY','live_orders_enabled':False},train,test
