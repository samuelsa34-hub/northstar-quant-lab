# NORTHSTAR | Desktop Quant Lab

**Samuel Saint-Aimé · Research portfolio**

The v0.2 application is provided as the independent Python package quantlab. It has eight tabs: backtesting, option pricing, option structures, rates and FX, advanced derivatives, risk, lessons and author.

## Data and execution

The desktop engine expects a date-indexed wide panel of complete positive adjusted closing prices. It uses synthetic data by default. Signals at close t are executed at close t+1; the subsequent return is earned after that fill. Costs and borrow fees are explicit, exposure is capped at target, and the 70/30 chronological split starts the holdout from cash. The OHLCV engine in the separate northstar package uses different conventions. Neither engine models actual liquidity or all real-market risks.

## Curriculum

- 24 signal and allocation methods, 18 runnable from prices alone; additional six require external point-in-time inputs.
- 25 option structures, including limited-risk spreads, synthetic forwards, ratio spreads, collars, straddles, boxes and condors.
- 13 advanced derivatives lessons: Black-76, Bachelier, binary options, Asian, barrier, lookback, IV surfaces, scenario repricing, curves, swaps, swaptions, CDS and delta hedging.
- 8 separate mathematical research experiments documented in ADVANCED_MATH.md.

The lesson definitions in quantlab/courses.py and quantlab/hull_lessons.py are the canonical sources. Run python scripts/build_quantlab_docs.py to generate Markdown, PDF and PowerPoint documents. No copyrighted book PDF is included.

## Reproduce

Install using pip install -e '.[test]'. For PDF and PowerPoint generation also install reportlab and python-pptx. Run python main.py for the desktop GUI, python research_all.py --output outputs/desktop for the 18 synthetic backtests, and python -m research_math.run --output outputs/math.json for the advanced research.

All prices and results are illustrative. No live orders, market-data subscription or AI broker integration. No demonstrated investment performance.
