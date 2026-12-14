<div align="center">

# NORTHSTAR QUANT LAB
### Mathematical finance · Quantitative research · Derivatives

**Samuel Saint-Aimé — Independent research portfolio**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/) ![Research](https://img.shields.io/badge/Stage-Research%20prototype-087F83) ![Execution](https://img.shields.io/badge/Live%20orders-disabled-64748B)

*From mathematical ideas to falsifiable numerical experiments.*

</div>

## Advanced Mathematical Finance / v0.3 research track

This repository hosts original educational implementations and a bilingual research programme. The present release contains eight self-contained mathematical experiments; the earlier desktop v0.2 archive is a separate deliverable and is not claimed to be present in this commit.

| Research | Mathematics | Implementation |
|---|---|---|
| Robust exotic pricing | Martingale optimal transport | [transport.py](research_math/transport.py) |
| Rough volatility | Fractional Gaussian processes | [rough.py](research_math/rough.py) |
| Path signatures | Tensor algebra / iterated integrals | [signatures.py](research_math/signatures.py) |
| Market activity | Self-exciting point processes | [hawkes.py](research_math/hawkes.py) |
| Execution | Quadratic optimization | [execution.py](research_math/execution.py) |
| Market making | Stochastic control approximation | [market_making.py](research_math/market_making.py) |
| Correlation risk | Random matrix theory | [random_matrix.py](research_math/random_matrix.py) |
| Variance replication | Log contract / static hedging | [variance_swap.py](research_math/variance_swap.py) |

## Run locally

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-research.txt
    python -m research_math.run --output research_results.json
    python -m pytest -q
    python -m research_math.gui

Tkinter is optional for the desktop menu. On Linux it may require a separate system package. No market data subscription, broker API or credentials are required.

## Research documentation

- [Research papers and mathematical derivations](docs/ADVANCED_MATH.md)
- [Experimental protocol and future research agenda](docs/RESEARCH_PROTOCOL.md)
- [Author and project positioning](docs/AUTHOR.md)

All experiments are synthetic and educational, not proof of tradable alpha or dealer-grade model accuracy. No real orders are sent. References are credited; no copyrighted book or paper is redistributed.
