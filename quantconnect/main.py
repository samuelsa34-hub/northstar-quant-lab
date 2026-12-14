from AlgorithmImports import *

class NorthstarEquityPrototype(QCAlgorithm):
    """LEAN research example, not validated in LEAN; no live trading allowed."""
    def initialize(self):
        if self.live_mode:
            raise RuntimeError('Live mode disabled in this prototype')
        self.set_start_date(2017,1,1)
        self.set_end_date(2024,12,31)
        self.set_cash(100000)
        self.symbol = self.add_equity('SPY', Resolution.MINUTE).symbol
        self.fast = self.sma(self.symbol,20,Resolution.DAILY)
        self.slow = self.sma(self.symbol,100,Resolution.DAILY)
        self.set_warm_up(100,Resolution.DAILY)
        self.schedule.on(self.date_rules.every_day(self.symbol), self.time_rules.after_market_open(self.symbol,5), self.rebalance)
    def rebalance(self):
        if self.is_warming_up or not self.slow.is_ready or not self.fast.is_ready: return
        self.set_holdings(self.symbol, .25 if self.fast.current.value > self.slow.current.value else 0.)
