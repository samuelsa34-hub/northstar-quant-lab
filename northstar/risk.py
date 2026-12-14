from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Limits:
    max_weight: float=.25
    max_daily_loss: float=.02
    max_drawdown: float=.05
    def __post_init__(self):
        if not all(math.isfinite(x) and 0<x<=1 for x in (self.max_weight,self.max_daily_loss,self.max_drawdown)):
            raise ValueError('invalid limits')

class RiskGate:
    """Session close/open checks; persistent drawdown latch, no intraday guarantee."""
    def __init__(self, capital, limits=Limits()):
        if not math.isfinite(capital) or capital<=0: raise ValueError('capital')
        self.peak=capital; self.limits=limits; self.halted=False
    def target(self, desired, equity, prior_close):
        if not all(math.isfinite(x) for x in (desired,equity,prior_close)) or prior_close<=0 or equity<=0:
            self.halted=True; return 0.
        self.peak=max(self.peak,equity)
        if equity/self.peak-1<=-self.limits.max_drawdown: self.halted=True
        if self.halted or equity/prior_close-1<=-self.limits.max_daily_loss: return 0.
        return min(max(desired,0.),self.limits.max_weight)
