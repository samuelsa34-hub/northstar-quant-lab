"""V0.3: timestamped quote replay, defined-risk European verticals only."""
from dataclasses import dataclass
from datetime import datetime
import math
from .options import black_scholes

def implied_vol(price,s,k,t,r,kind="call",q=0.,tol=1e-8):
    if not math.isfinite(price) or price<0: raise ValueError("price")
    lo,hi=1e-6,5.
    def value(v): return black_scholes(s,k,t,r,v,kind,q)["price"]
    if not value(lo)-tol<=price<=value(hi)+tol: raise ValueError("outside supported model range")
    for _ in range(100):
        mid=(lo+hi)/2; v=value(mid)
        if abs(v-price)<tol: return mid
        if v<price: lo=mid
        else: hi=mid
    return (lo+hi)/2

@dataclass(frozen=True)
class Quote:
    symbol:str
    underlying:str
    timestamp:datetime
    expiry:datetime
    strike:float
    kind:str
    bid:float
    ask:float
    multiplier:int=100
    exercise:str="European"
    def __post_init__(self):
        if any(t.utcoffset() is None for t in (self.timestamp,self.expiry)) or self.timestamp>=self.expiry: raise ValueError("timestamps")
        if not self.symbol or not self.underlying or self.kind not in ("call","put") or self.exercise!="European" or self.multiplier!=100: raise ValueError("unsupported contract")
        if not all(math.isfinite(x) for x in (self.strike,self.bid,self.ask)) or self.strike<=0 or not 0<=self.bid<=self.ask: raise ValueError("quote")

def _pair(a,b,now,max_age):
    if now.utcoffset() is None or max_age<0 or now>=a.expiry or now>=b.expiry: raise ValueError("time")
    if a.symbol==b.symbol or (a.underlying,a.expiry,a.kind,a.multiplier)!=(b.underlying,b.expiry,b.kind,b.multiplier) or a.strike==b.strike: raise ValueError("not a vertical")
    if any(not 0<=(now-x.timestamp).total_seconds()<=max_age for x in (a,b)): raise ValueError("future or stale quote")

@dataclass(frozen=True)
class Vertical:
    long:Quote
    short:Quote
    debit:float
    fee:float
    count:int
    @property
    def max_loss(self): return self.debit*self.long.multiplier*self.count+self.fee*2
    def close(self,long_quote,short_quote,now,max_age=60):
        _pair(long_quote,short_quote,now,max_age)
        def identity(x): return (x.symbol,x.underlying,x.expiry,x.kind,x.strike,x.multiplier)
        if identity(long_quote)!=identity(self.long) or identity(short_quote)!=identity(self.short): raise ValueError("contract mismatch")
        if now<max(self.long.timestamp,self.short.timestamp): raise ValueError("close before entry")
        return (long_quote.bid-short_quote.ask-self.debit)*self.long.multiplier*self.count-2*self.fee
    def settle(self,spot,at):
        if at!=self.long.expiry or not math.isfinite(spot) or spot<0: raise ValueError("settlement")
        def intrinsic(x): return max(spot-x.strike,0) if x.kind=="call" else max(x.strike-spot,0)
        return (intrinsic(self.long)-intrinsic(self.short)-self.debit)*self.long.multiplier*self.count-self.fee

def open_vertical(long,short,now,count=1,fee_per_contract=.65,max_age=60):
    _pair(long,short,now,max_age)
    if (long.kind=="call" and long.strike>=short.strike) or (long.kind=="put" and long.strike<=short.strike): raise ValueError("debit vertical only")
    debit=long.ask-short.bid
    if not 0<debit<abs(long.strike-short.strike) or type(count) is not int or count<1 or not math.isfinite(fee_per_contract) or fee_per_contract<0: raise ValueError("invalid entry")
    return Vertical(long,short,debit,2*count*fee_per_contract,count)
