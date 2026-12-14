"""V0.6: configurable illustrative risk rules; no claim of firm compliance."""
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo
import math

@dataclass(frozen=True)
class Rules:
    initial_capital:float
    daily_loss:float=.02
    total_loss:float=.05
    trailing:bool=True
    timezone:str="America/New_York"
    max_gross:float=.75
    def __post_init__(self):
        if not math.isfinite(self.initial_capital) or self.initial_capital<=0 or not all(math.isfinite(x) and 0<x<=1 for x in (self.daily_loss,self.total_loss,self.max_gross)):
            raise ValueError("rules")
        ZoneInfo(self.timezone)

class PropGate:
    def __init__(self,rules):
        self.rules=rules; self.peak=rules.initial_capital; self.day_start=rules.initial_capital
        self.day=None; self.last=None; self.last_equity=rules.initial_capital; self.halted=False; self.daily_halted=False
    def observe(self,at,equity,gross_notional):
        if at.utcoffset() is None or (self.last is not None and at<=self.last) or not all(math.isfinite(x) for x in (equity,gross_notional)) or gross_notional<0:
            self.halted=True; return "invalid_snapshot"
        day=at.astimezone(ZoneInfo(self.rules.timezone)).date()
        if day!=self.day:
            self.day=day; self.day_start=self.last_equity; self.daily_halted=False
        self.last=at; self.last_equity=equity; self.peak=max(self.peak,equity)
        base=self.peak if self.rules.trailing else self.rules.initial_capital
        if equity<=base-self.rules.initial_capital*self.rules.total_loss or equity<=0: self.halted=True
        if equity<=self.day_start-self.rules.initial_capital*self.rules.daily_loss: self.daily_halted=True
        if self.halted: return "total_stop"
        if self.daily_halted: return "daily_stop"
        if gross_notional>equity*self.rules.max_gross: return "exposure_stop"
        return "ok"
