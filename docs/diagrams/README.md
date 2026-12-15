# NORTHSTAR — Atlas technique visuel

Schémas SVG versionnés et consultables dans GitHub, avec sources modifiables. Les flux sont pédagogiques; ils ne démontrent ni intégration réelle des API ni fonctionnement en production.

## 01 — Architecture globale
![Architecture générale](01-system.svg)
[Source SVG](01-system.svg) · [Guide architecture](../01-architecture.md)

## 02 — Système multi-agents
![Graphe agents](02-agent-dag.svg)
Les flèches représentent les dépendances principales. Audit reçoit également les revues des six autres rôles, en plus de Risk. Voir la définition exhaustive dans [roles.py](../../northstar/multiagent/roles.py).
[Guide A à Z](../08-multiagent-master-guide.md)

## 03 — Connexion des plateformes
![Plateformes](03-platforms.svg)
LEAN et Alpaca sont volontairement séparés : pas de liaison automatique depuis les modèles.
[Configuration hybride](../../configs/agents.hybrid.json)

## 04 — Chronologie du backtesting
![Chronologie](04-backtest.svg)
[Code backtest](../../northstar/backtest.py)

## 05 — Contrôles et revue humaine
![Contrôles](05-risk.svg)
[Filtre déterministe](../../northstar/multiagent/policy.py) · [Préparation paper](../07-paper-production-runbook.md)

## Illustrations des cours
[Atlas pédagogique](../academy/10-atlas.md) · [Figures SVG](../academy/figures/) · [Architecture Mermaid](../academy/07-architecture.md)

**Limites** : les comptes de modèles, l'import LEAN, le broker paper et le passage au réel ne sont pas validés en conditions réelles. Aucun ordre réel n'est autorisé.
