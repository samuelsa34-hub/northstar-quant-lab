# Research protocol

## Reproduce

Run python -m research_math.run --output research_results.json and python -m pytest -q. All data are synthetic; random experiments use fixed seeds. No market returns or dealer prices are represented. Parameters are fixed in the demo functions and can be altered for sensitivity analysis.

## Pre-register next empirical studies

1. Rough volatility: estimate H by asset and time scale; compare realized volatility estimators, bootstrap confidence intervals using blocks, control microstructure noise.
2. Hawkes: fit to licensed timestamped transactions, remove intraday seasonality, test time-rescaling residuals on a chronological holdout.
3. Signatures: compare to conventional price and volatility features, fit scalers inside training folds, use a purged walk-forward split, report costs and multiple testing.
4. Martingale transport: infer marginals from arbitrage-free option quotes, verify convex order, quantify grid convergence and bid/ask uncertainty.
5. Execution: estimate market impact and volatility from historical execution records; compare to TWAP and VWAP against implementation shortfall; avoid market impact double counting.
6. Market making: event-driven limit order book replay with realistic queue priority, fees, adverse selection and inventory stops.
7. Random matrices: historical point-in-time universe, rolling sample covariance, compare shrinkage, risk parity and equal weight, report turnover and out-of-sample risk.
8. Variance: compare discrete strike replication to market variance swap quotes when licensed data permit, vary jump assumptions and strike extrapolation.

## Future mathematics roadmap (not implemented)

- Rough Bergomi and Heston calibration; fractional Volterra kernels.
- Dupire local volatility and arbitrage-free SVI/SSVI surfaces.
- Fourier/COS pricing and characteristic functions; jump diffusion.
- PDE finite differences and American exercise free boundaries.
- Longstaff-Schwartz least-squares Monte Carlo for callable exotics.
- Copulas, tail dependence, correlation and dispersion derivatives.
- Schrödinger bridges, entropic optimal transport and robust calibration.
- HJB control and reinforcement learning with explicit execution constraints.
- Extreme value theory, POT/GPD, and liquidity stress scenarios.
- Kalman filtering, hidden Markov models and online change detection.

No claim of empirical significance is permitted without real data and out-of-sample inference. Tests establish code invariants, not investment returns. Independent review is required before any operational use.
