# NORTHSTAR QUANT LAB — v0.1.0

Laboratoire pédagogique de recherche systématique US equities et options. **Prototype de recherche, données synthétiques par défaut, aucun ordre réel.** Les paramètres ne sont pas des recommandations d'investissement.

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

All examples use synthetic data. The research extension is not a calibrated dealer pricer, proven alpha strategy or live trading engine. Earlier separately delivered v0.2 files are not claimed to be included in this repository.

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
