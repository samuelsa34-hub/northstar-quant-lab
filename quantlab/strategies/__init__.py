from . import equity,trend,statarb,ml,cross_asset
# Only strategies using price panels alone are automatically executable in the GUI.
REGISTRY={
 'Price momentum':equity.momentum,'Low volatility':equity.low_vol,'Residual momentum':equity.residual_momentum,
 'Multifactor momentum/low vol':equity.multifactor,'Single MA':trend.sma,'Two MA':trend.crossover,'Three MA':trend.triple_ma,
 'Donchian breakout':trend.breakout,'Sector rotation':trend.sector_rotation,'Time-series momentum':trend.time_series,
 'Inverse volatility':trend.inverse_vol,'Dual momentum':trend.dual_momentum,'Mean reversion':statarb.reversal,
 'Pairs trading':statarb.pairs,'Cluster mean reversion':statarb.cluster_reversal,'Bollinger reversal':statarb.bollinger,
 'KNN walk-forward':ml.knn,'Volatility targeting':cross_asset.vol_target}
