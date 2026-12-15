# NORTHSTAR QUANT LAB

Laboratoire pédagogique de recherche systématique US equities et options. **Prototype de recherche, données synthétiques par défaut, aucun ordre réel.** Les paramètres ne sont pas des recommandations d'investissement.

**[Commencer ici : NORTHSTAR ACADEMY — parcours A à Z](docs/academy/README.md)** · **[Nouveau : Options de A à Z — cours complet, PDF, slides et librairie Python](options-de-A-a-Z/README.md)** ([version interactive](https://samuelsa34-hub.github.io/northstar-quant-lab/)) · [Atlas des modèles](docs/academy/10-atlas.md) · [Exercices corrigés](docs/academy/08-workshops.md)

## Architecture visuelle

[Consulter l’atlas technique complet](docs/diagrams/README.md)

![Architecture NORTHSTAR](docs/diagrams/01-system.svg)

## Démarrage (Mac, Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[test]'
pytest -q
python examples/demo.py --strategy trend
python examples/demo.py --strategy momentum
```
CSV personnel : `date,open,high,low,close,volume`, dates croissantes uniques, une action ou ETF, OHLC ajustés de manière cohérente. `python examples/demo.py --csv votre.csv --strategy reversion`. Vérifier droits, sessions, delistings, splits/dividendes et dates de disponibilité. Ne pas publier de données payantes.

## Architecture
| Module | Fonction | État |
|---|---|---|
| `data.py` | Validation OHLCV, générateur synthétique | testé localement |
| `strategies.py` | Tendance, momentum, réversion, breakout | testé localement |
| `backtest.py` | Signal clôture, exécution ouverture suivante, cash, frais | testé localement |
| `risk.py` | Poids, perte quotidienne, arrêt drawdown | observations journalières |
| `validation.py` | Folds chronologiques, bootstrap blocs | paramètres fixes |
| `options.py` | Black-Scholes européen, Greeks, payoff spread | pas de backtest options |
| `paper.py` | Broker en mémoire, bid/ask, déduplication | pas de broker connecté |
| `agents.py` | 8 rôles consultatifs, SDK optionnel | non exécuté avec un LLM |
| `quantconnect/main.py` | Exemple LEAN US equity | non compilé dans LEAN, mode live interdit |

## Recherche → exploitation
Données point-in-time → hypothèse enregistrée → signal causal → simulateur → OOS/robustesse → revue indépendante → paper externe → rapprochement → décision humaine de mise en production. La dernière étape n'est pas implémentée. Aucun agent ne possède de clé de broker ou de capacité d'ordre.

## Documentation
Voir `docs/` et `agents/README.md`. Les exemples n'impliquent aucune performance attendue, les pertes réelles peuvent dépasser les limites simulées. Vérifier les règles de la prop firm choisie; aucun challenge spécifique n'est configuré.


## Advanced Mathematical Finance — research extension v0.3

**Samuel Saint-Aimé · Independent research portfolio**

Eight original educational research modules: martingale optimal transport, fractional Brownian roughness, path signatures, Hawkes point processes, optimal execution, inventory-aware market making, random matrix covariance cleaning and variance swap replication.

- [Mathematical research notes and academic references](docs/ADVANCED_MATH.md)
- [Research protocol and advanced roadmap](docs/RESEARCH_PROTOCOL.md)
- [Author](docs/AUTHOR.md)

```bash
pip install -e '.[test]'
python -m research_math.run --output research_results.json
python -m pytest -q
python -m research_math.gui
```

All examples use synthetic data. The research extension is not a calibrated dealer pricer, proven alpha strategy or live trading engine. The v0.2 Python desktop source is integrated as a separate quantlab package; previously delivered PDF/PPTX binaries are not copied byte-for-byte.

## Extension intégrée — V0.2 à V0.6 et préflight V1.0

| Module | Contenu |
|---|---|
| [portfolio](northstar/portfolio.py) | Multi-actifs, momentum transversal et benchmark |
| [option_chain](northstar/option_chain.py) / [option_replay](northstar/option_replay.py) | IV et replay de verticals européens |
| [research](northstar/research.py) | Nested validation, stress, covariance et allocation |
| [orchestrator](northstar/orchestrator.py) | 8 revues IA, contrats JSON, timeout et abstention |
| [propfirm](northstar/propfirm.py) / [ledger](northstar/ledger.py) | Règles illustratives et paper SQLite durable |
| [paper_adapter](northstar/paper_adapter.py) | Connecteur Alpaca paper uniquement, tests mockés |
| [readiness](northstar/readiness.py) | Préflight documentaire, aucun live |

```bash
python examples/full_pipeline.py
pytest -q
```

[Guide multi-actifs/options](docs/05-multiasset-options.md) · [Guide recherche/agents/risque](docs/06-research-agents-risk.md) · [Runbook paper](docs/07-paper-production-runbook.md). Aucun test réel de broker ou de LLM; pas de données de marché sous licence ni de certification prop firm. Le code est un prototype pédagogique, non un système de production.


## Desktop Quant Lab — v0.2 source integration

**Samuel Saint-Aimé · Independent research portfolio**

The original multi-asset desktop package is now available alongside the `northstar` and `research_math` packages.

```bash
pip install -e '.[test]'
python main.py
python -m quantlab list
python -m quantlab course 'Pairs trading'
python -m quantlab course 'Black-76'
python -m quantlab backtest 'Price momentum'
python research_all.py --output outputs/desktop
python examples/derivatives_demo.py
python -m research_math.run --output outputs/math.json
```

- [Desktop lab and methodology](docs/DESKTOP_LAB.md)
- [24 signal lessons and 25 option structures](quantlab/courses.py)
- [13 advanced derivatives lessons](quantlab/hull_lessons.py)
- [Pricing modules](quantlab/pricing)
- [Strategy modules](quantlab/strategies)
- [GitHub profile template](docs/GITHUB_PROFILE.md)
- [Numerical research results](docs/NUMERICAL_RESULTS.md)

The 62 lessons are available through the desktop menu or command line. The price panel is synthetic by default. The separate `northstar` package uses OHLCV data; `quantlab` uses adjusted closing price panels. These simulators have different timing assumptions and must not be conflated.

Generate the Markdown/PDF curriculum and an 11-slide presentation using `pip install -r requirements-desktop.txt` then `python scripts/build_quantlab_docs.py`. The dedicated GitHub Actions workflow generates downloadable study materials and synthetic research outputs.

No copyrighted book PDFs, commercial market data, credentials or account information are included. No live orders or claims of investment profitability.

## Multi-Agent Desk — orchestration hybride

```bash
python -m northstar.multiagent run --out outputs/agent_report.json
python -m northstar.multiagent list
pytest -q
```
Démonstration sans clé, huit rôles dans un DAG, mémoire SQLite et blocage par défaut. Pour OpenAI/Claude, voir [le guide A à Z](docs/08-multiagent-master-guide.md) et les [configurations](configs/). Les SDK sont optionnels et testés avec des doubles; aucun appel réel ni ordre autorisé.
