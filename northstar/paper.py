from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Order:
    id: str
    symbol: str
    quantity: float  # signed shares

class PaperBroker:
    """In-memory simulated broker: long only, idempotent order IDs, no API or live routes."""
    def __init__(self,cash=100000.,cost_bps=3.):
        if not math.isfinite(cash) or cash<=0 or not math.isfinite(cost_bps) or not 0<=cost_bps<10000: raise ValueError('config')
        self.cash=cash; self.rate=cost_bps/10000; self.positions={}; self.fills={}
    def submit(self, order, bid, ask):
        if order.id in self.fills:
            old,fill=self.fills[order.id]
            if old!=order: raise ValueError('duplicate order ID with changed payload')
            return fill.copy()
        if not order.id or not order.symbol or not all(math.isfinite(x) for x in (order.quantity,bid,ask)) or not 0<bid<=ask or order.quantity==0: raise ValueError('order/quote')
        price=ask if order.quantity>0 else bid; fee=abs(order.quantity)*price*self.rate
        pos=self.positions.get(order.symbol,0)+order.quantity; cash=self.cash-order.quantity*price-fee
        if pos< -1e-9 or cash< -1e-9: raise ValueError('cash/position constraint')
        self.positions[order.symbol]=pos; self.cash=cash
        fill={'id':order.id,'price':price,'quantity':order.quantity,'fee':fee}; self.fills[order.id]=(order,fill)
        return fill.copy()
