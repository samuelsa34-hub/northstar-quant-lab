# Advanced Mathematical Finance — Research notes

Eight original numerical demonstrations, based on established research. Each includes a hypothesis, mathematical formulation, reproduction and limitation. French explanation with English technical terminology.

## 1. Transport optimal martingale — exotic pricing

A trader observes liquid vanilla option prices but needs to value a path-dependent claim. Instead of assuming a unique stochastic model, discretize two risk-neutral marginals on forward-normalized state grids x_i and y_j. Let pi_ij be their joint mass. Solve a linear program:

    min/max sum_ij pi_ij g(x_i,y_j)
    sum_j pi_ij = p_i; sum_i pi_ij = q_j
    sum_j pi_ij (y_j - x_i) = 0; pi_ij >= 0.

The last constraint enforces the martingale property. A feasible coupling produces model-consistent bounds for the chosen discrete distributions. Discount at maturity. Experiment: use x=(90,110), equal weights, y=(60,90,110,140), equal weights, and forward-start payoff max(y-x,0). Report both extremal couplings. Equal means alone do not ensure feasibility; convex order is required. In practice the marginals must be inferred from arbitrage-free option surfaces and discretization error studied. No assertion that these are market bounds for a specific asset.

Reference: Beiglböck, Henry-Labordère, Penkner, 2013, *Model-independent bounds for option prices—a mass transport approach*, https://arxiv.org/abs/1106.5929 .

## 2. Rough volatility — fractional Gaussian processes

La volatilité peut présenter une irrégularité à petite échelle que la diffusion brownienne standard représente mal. For fractional Brownian motion B_H, covariance on [0,1] is

    Cov(B_H(t),B_H(s)) = (t^(2H)+s^(2H)-|t-s|^(2H))/2.

Increment second moments scale as lag^(2H). Estimate H by half the log-log regression slope; simulate covariance via Cholesky. Compare H = 0.1, 0.3, 0.5, 0.7 with multiple paths. A fitted H is sensitive to measurement noise, sampling, overlapping increments and model misspecification. This is a roughness diagnostic, not rough Bergomi pricing, nor a tradable volatility signal.

References: Gatheral, Jaisson, Rosenbaum, *Volatility is rough*, https://arxiv.org/abs/1410.3394 ; Bayer, Friz, Gatheral, *Pricing under rough volatility*, https://doi.org/10.1080/14697688.2015.1099717 .

## 3. Path signatures — beyond terminal returns

Deux prix peuvent avoir le même rendement final et des trajectoires très différentes. For a piecewise-linear path with increments d_i, the first two signature levels satisfy

    S1 = sum_i d_i
    S2 = sum_i (d_1+...+d_(i-1)) tensor d_i + (d_i tensor d_i)/2.

The shuffle identity is S2+S2^T = S1 tensor S1. Embed a scalar path into lead/lag coordinates by moving the lead then lag for every increment. The antisymmetric level-two component equals the sum of squared increments. Compare [0,1,0] and [0,2,0]. They have the same endpoints but quadratic variations 2 and 8. Possible future application: train regularized predictors on past signatures, compare against lagged returns, volatility and momentum; hold out later time periods. Present code does not predict returns.

Reference: *Signature Trading: A Path-Dependent Extension of the Mean-Variance Framework with Exogenous Signals*, https://arxiv.org/abs/2308.15135 .

## 4. Hawkes processes — clustering of market activity

Les transactions ne sont pas nécessairement indépendantes dans le temps. A univariate exponential Hawkes model has intensity

    lambda(t)=mu + sum_{ti<t} alpha exp(-beta(t-ti)).
    n = alpha/beta < 1; stationary rate = mu/(1-n).

The integrated intensity over [0,T] is mu*T + alpha/beta sum_i(1-exp(-beta*(T-ti))). Point-process log likelihood is the sum of log intensities at events minus that integral. Simulate via thinning with an upper intensity bound, starting with empty history. Compare observed event rates across branching ratios. The initial transient and random sampling mean equality with the stationary rate is not exact. Real tick data require market hours, seasonality, quote/trade classification, likelihood calibration and residual tests. A multivariate process is needed to distinguish buy/sell or cross-asset excitation.

Reference: Bacry, Mastromatteo, Muzy, *Hawkes processes in finance*, https://arxiv.org/abs/1502.04592 .

## 5. Optimal execution — trading cost versus price risk

A large order should be split under assumptions about impact and uncertain prices. Let x_0=X and x_N=0 be remaining shares, v_k=x_(k-1)-x_k, dt=T/N. Minimize

    J = eta/dt sum_k v_k^2 + lambda sigma^2 dt sum_k x_k^2.

The first term is temporary impact; the second is a penalty for variance of exposure under independent arithmetic price increments. Differentiation gives

    (2c+r)x_k - c x_(k-1) - c x_(k+1)=0
    c=eta/dt; r=lambda sigma^2 dt.

Solve the tridiagonal system. For lambda=0 the solution is uniform TWAP. Increasing lambda tends to accelerate liquidation, trading higher impact for lower variance in this model. No permanent nonlinear impact, spread, queueing or uncertain volume. In production these assumptions must be calibrated.

Reference: Almgren, Chriss, *Optimal execution of portfolio transactions*, https://www.risk.net/journal-risk/2161150/optimal-execution-portfolio-transactions .

## 6. Market making — inventory control

A market maker earns spread in exchange for inventory risk and adverse selection. The approximate Avellaneda-Stoikov quote center and spread under stylized assumptions are

    reservation = mid - q gamma sigma^2 (T-t)
    spread = gamma sigma^2 (T-t) + 2/gamma log(1+gamma/kappa).

Positive inventory lowers the quote center to encourage sales. An exponential intensity decays with distance from mid. Simulated Bernoulli fills are a discrete approximation, with a hard inventory limit and mark-to-market P&L. No queue position, fees, adverse selection, order book or actual execution. A positive synthetic P&L is not evidence of profitability. Vary inventory and inspect both quote shifts.

Reference: Avellaneda, Stoikov, 2008, *High-frequency trading in a limit order book*, https://doi.org/10.1080/14697680701381228 .

## 7. Random matrix theory — noisy portfolio risk

For independent standardized observations under ideal asymptotic assumptions, the upper Marcenko-Pastur edge is approximately

    lambda_plus = (1+sqrt(N/(T-1)))^2.

Diagonalize the sample correlation, replace bulk eigenvalues below the edge with their mean, reconstruct and normalize the diagonal. Compare unconstrained minimum-variance weights w=C^-1 1/(1^T C^-1 1). The numerical experiment uses 40 independent synthetic train/test draws from a known equal-correlation Gaussian covariance. Assess mean holdout variance and fraction of wins. Correlation is covariance in this unit-variance simulation only. The clipping rule is a heuristic, not a proof of optimal shrinkage; unequal volatility, heavy tails, structural change, fees and leverage require further work.

Reference: Laloux, Cizeau, Bouchaud, Potters, 1999, *Noise dressing of financial correlation matrices*, https://doi.org/10.1103/PhysRevLett.83.1467 .

## 8. Variance swap — static replication

A variance swap exchanges realized variance against a fixed annualized variance strike. Under continuous paths, deterministic rates and a sufficiently rich arbitrage-free strip of European options, the idealized fair variance rate is

    K_var = 2 exp(rT)/T * [integral_0^F P(K)/K^2 dK
                            + integral_F^infty C(K)/K^2 dK].

This follows from the static replication of a log contract and Ito calculus. With Black forward premiums at constant volatility 25%, the theoretical result is 0.0625. Integrate finite strike grids with the trapezoid rule; compare narrow and wide ranges. A real swap has discrete sampling and contractual details; jumps, sparse wings, bid/ask and extrapolation alter valuation. The reported quantity is variance, not volatility (volatility is its square root).

References: Derman et al., *Variance Swaps*, https://doi.org/10.1002/9781119289258.ch4 ; *Variance Swap Replication: Discrete or Continuous?*, https://doi.org/10.3390/jrfm11010011 .

## Background reading

Kakushadze and Serur, *151 Trading Strategies*, https://ssrn.com/abstract=3247865 .
John C. Hull, *Options, Futures, and Other Derivatives*, Pearson.
The experiments and code in Northstar are original pedagogical implementations of established concepts, not novel mathematical theorems or paper reproductions.
