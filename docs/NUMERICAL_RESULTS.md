# Northstar — Numerical research results

Independent local numerical calculations using the same parameters and equations as the published demo routines. Rounded values below; this is not a full execution of the remote test suite. Reproduce the repository routines with `python -m research_math.run --output research_results.json`. All data are synthetic; no empirical investment performance is claimed.

## 1. Robust forward-start call

Risk-neutral forward-normalized marginals x=(90,110), p=(0.5,0.5); y=(60,90,110,140), q=(0.25 each), r=0. Solve the two linear programs with the martingale constraint. Lower bound **9.375**, upper bound **13.125**. Width **3.75** currency units per unit payoff. Marginals alone do not fix a unique path-dependent price.

## 2. Roughness estimator

256 Gaussian paths, 256 increments per path, seed 21; log second-moment regression over lags 1,2,4,8,16,32.

| True H | Estimated H |
|---:|---:|
| 0.1 | 0.1008 |
| 0.3 | 0.3021 |
| 0.5 | 0.5042 |
| 0.7 | 0.7090 |

This confirms the estimator in the chosen synthetic model, not its accuracy on market volatility. No confidence intervals are estimated here.

## 3. Path signatures

Paths (0,1,0) and (0,2,0) end at the same value but have lead-lag quadratic variation 2 and 8 respectively. This is an exact algebraic check, not a return forecast.

## 4. Hawkes event intensity

mu=0.8, beta=1, horizon=1000, seed 17; one realization from empty history.

| Branching ratio | Observed event rate | Stationary theoretical rate |
|---:|---:|---:|
| 0.0 | 0.843 | 0.800 |
| 0.3 | 1.243 | 1.143 |
| 0.6 | 2.358 | 2.000 |
| 0.8 | 4.683 | 4.000 |

Clustering increases expected event activity in the model. Sampling uncertainty and transient effects remain; a single path is not a statistical validation.

## 5. Optimal execution

10,000 shares, 20 equal intervals, horizon=1, eta=0.0001, sigma=2.

| Risk aversion | Temporary impact (currency) | Exposure variance (currency squared) | First slice (shares) |
|---:|---:|---:|---:|
| 0 | 10000.00 | 123500000 | 500.00 |
| 0.00001 | 10032.89 | 116796777 | 560.04 |
| 0.0001 | 11883.90 | 78895772 | 988.67 |
| 0.001 | 31237.67 | 22794006 | 2701.58 |

A higher penalty on uncertainty accelerates liquidation but increases modeled impact. No actual execution data.

## 6. Market making

Mid 100, gamma=0.1, sigma=2, kappa=1.5, remaining horizon=1.

| Inventory | Bid | Ask |
|---:|---:|---:|
| -5 | 101.1546 | 102.8454 |
| 0 | 99.1546 | 100.8454 |
| 5 | 97.1546 | 98.8454 |

These theoretical quotes can cross the mid under inventory pressure; the toy passive fill simulator clips them to the mid. This is not a deployable quoting algorithm.

## 7. Random matrix correlation cleaning

40 independent synthetic train/test pairs, 30 unit-variance assets with true pairwise correlation 0.25, 80 training and 500 test observations, seed 7. Unconstrained minimum-variance allocations.

| Estimator | Mean out-of-sample portfolio variance |
|---|---:|
| Raw sample correlation | 0.421931 |
| Spectral clipping | 0.298919 |

Relative reduction: approximately 29.16%; the cleaned estimator won in 40/40 simulated splits. The data-generating process deliberately has a simple known factor structure. This finding cannot be generalized to actual markets; no costs, leverage constraints or nonstationarity included.

## 8. Variance swap strip

Black forward model, F=100, T=1, vol=25%, r=3%, 1001 log-spaced strikes on each side.

| Strike range / F | Replicated annualized variance |
|---|---:|
| 0.8–1.2 | 0.04832335 |
| 0.5–2.0 | 0.06243774 |
| 0.05–5.0 | 0.06250066 |
| Analytical target | 0.06250000 |

The narrow strip misses tail contributions; the wide strip converges near the target under the assumed continuous lognormal model. In real markets, tails and missing quotes create uncertainty.

See [mathematical assumptions and references](ADVANCED_MATH.md). No claim of novel theorem, empirical alpha or production readiness.
