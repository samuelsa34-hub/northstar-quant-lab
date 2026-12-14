"""Same-expiry payoff per share; no early exercise, fees, financing or contract multiplier."""
from dataclasses import dataclass
import numpy as np
@dataclass(frozen=True)
class Leg:
    kind:str
    strike:float
    quantity:float
    premium:float=0.
    def pnl(self,spot):
        s=np.asarray(spot,float)
        if self.kind=='call': value=np.maximum(s-self.strike,0)
        elif self.kind=='put': value=np.maximum(self.strike-s,0)
        elif self.kind=='stock': value=s
        else: raise ValueError('Unknown leg')
        return self.quantity*(value-self.premium)
# Relative strikes and signed quantities. All prices derived independently by BSM in GUI.
STRUCTURES={
 'Long call':[('call',1,1)],'Long put':[('put',1,1)],'Covered call':[('stock',1,1),('call',1.05,-1)],
 'Protective put':[('stock',1,1),('put',.95,1)],'Bull call spread':[('call',1,1),('call',1.1,-1)],
 'Bear put spread':[('put',1,1),('put',.9,-1)],'Bull put spread':[('put',.9,1),('put',.95,-1)],
 'Bear call spread':[('call',1.1,1),('call',1.05,-1)],'Long straddle':[('call',1,1),('put',1,1)],
 'Long strangle':[('put',.95,1),('call',1.05,1)],'Short straddle':[('call',1,-1),('put',1,-1)],
 'Short strangle':[('put',.95,-1),('call',1.05,-1)],'Call butterfly':[('call',.9,1),('call',1,-2),('call',1.1,1)],
 'Put butterfly':[('put',.9,1),('put',1,-2),('put',1.1,1)],'Iron condor (credit)':[('put',.9,1),('put',.95,-1),('call',1.05,-1),('call',1.1,1)],
 'Iron butterfly (credit)':[('put',.9,1),('put',1,-1),('call',1,-1),('call',1.1,1)],
 'Collar':[('stock',1,1),('put',.95,1),('call',1.05,-1)],'Synthetic forward':[('call',1,1),('put',1,-1)],
 'Risk reversal':[('call',1.05,1),('put',.95,-1)],'Call ratio backspread':[('call',1,-1),('call',1.1,2)],
 'Put ratio backspread':[('put',1,-1),('put',.9,2)],'Box spread':[('call',.9,1),('call',1.1,-1),('put',1.1,1),('put',.9,-1)],
 'Strap':[('call',1,2),('put',1,1)],'Strip':[('call',1,1),('put',1,2)],'Call condor':[('call',.85,1),('call',.95,-1),('call',1.05,-1),('call',1.15,1)]}
def build(name,S,T,r,sigma,q=0.):
    from .options import bsm
    return [Leg(kind,S*k,qty,S if kind=='stock' else bsm(S,S*k,T,r,sigma,kind,q)) for kind,k,qty in STRUCTURES[name]]
def pnl(legs,spot): return sum((l.pnl(spot) for l in legs),start=np.zeros_like(np.asarray(spot,float)))
def bounds(legs):
    knots=sorted({0.,*(l.strike for l in legs if l.kind!='stock')}); vals=pnl(legs,knots); slope=sum(l.quantity for l in legs if l.kind in ('stock','call')); return {'min_pnl':-np.inf if slope<0 else float(min(vals)),'max_pnl':np.inf if slope>0 else float(max(vals))}
