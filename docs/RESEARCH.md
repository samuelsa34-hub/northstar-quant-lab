# Research protocol

1. Write hypothesis, mechanism and falsification criteria before examining results.
2. Define universe, dates, currency, corporate actions, timestamp conventions and data lineage. Never substitute today's membership for historical constituents. Raw adjusted closes are proxies; execution requires real quotes and corporate-action accounting.
3. Split chronologically (70/30 by default); use training/validation for parameter selection, and reserve a final untouched period. If evaluating many models, account for multiple comparisons; do not repeatedly reuse a holdout.
4. Construct signals using only known observations. Model fills no earlier than next close in quantlab. Use realistic commissions, spread, borrow availability and borrow costs; add liquidity and impact in future work.
5. Report CAGR, volatility, Sharpe (default risk-free 0), Sortino, drawdown, historical daily VaR and expected shortfall. VaR is not a maximum loss. Annualization assumes 252 observations/year; non-daily CSV needs a revised convention.
6. Compare gross benchmark with net strategy while stating mismatch. Stress fee levels, parameters, universe, time periods and market regime. Track return attribution and trade logs.
7. Reject or revise weak hypotheses; avoid live use without independent validation, paper trading, operational controls and broker reconciliation.

## Pricing checks

Use put-call parity, no-arbitrage bounds, monotonicity, numerical convergence, CRR early-exercise comparison and Monte Carlo standard errors. Model prices depend on assumptions and are not executable quotes. P&L plots exclude fees, funding and contract multiplier.

## Suggested exercise

Run price momentum on synthetic data, compare 70/30 metrics, then double trading costs. Change only one parameter at a time in training. Record hypotheses and never claim synthetic results are evidence of an edge.
