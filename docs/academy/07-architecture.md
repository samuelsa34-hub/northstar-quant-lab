# 07 — Architecture : de la recherche au paper trading

## Flux des trois moteurs

```mermaid
flowchart TD
    A["Données synthétiques ou CSV utilisateur"] --> B["northstar : OHLCV"]
    A --> C["quantlab : panel de clôtures"]
    D["Hypothèses de modèles"] --> E["research_math : expériences"]
    B --> F["Backtest / replay / ledger"]
    C --> G["Backtest / pricing / risque"]
    E --> H["Résultats JSON"]
    F --> I["Dossier de recherche"]
    G --> I
    H --> I
    I --> J["Revue agents et audit"]
    J --> K{"Préflight"}
    K -->|Échec ou données synthétiques| L["Bloqué"]
    K -->|Contrôles séparés| M["Paper uniquement, opérateur"]
    M --> N["Rapprochement et revue humaine"]
```

Les bibliothèques coexistent; ce schéma est conceptuel. La collecte automatique de tous les résultats dans un dossier unique et la connexion de tous les moteurs à un broker ne sont pas implicites. Les chemins de code et interfaces exacts doivent être vérifiés avant une intégration.

## Les agents

```mermaid
flowchart TD
    R["Research"] --> Q["Equity"]
    R --> O["Options"]
    R --> B["Backtest"]
    Q --> P["Portfolio"]
    O --> P
    B --> P
    B --> X["Execution"]
    P --> K["Risk"]
    X --> K
    K --> A["Audit"]
    A --> G{"Dossier recevable ?"}
    G -->|Non| Z["BLOCKED"]
    G -->|Oui| H["Revue humaine séparée"]
```

Ce graphe illustre les dépendances principales, pas la définition exhaustive du DAG. Voir [guide multi-agents](../08-multiagent-master-guide.md) et [code](../../northstar/multiagent/). Le moteur vérifie les contrats, les réponses, les budgets et les conditions de promotion. Un LLM ne calcule pas les fills, ne remplace pas un test et n'a pas de broker. Risk/Audit ont un veto; un dossier synthétique reste bloqué.

```bash
mkdir -p outputs
python -m northstar.multiagent run --out outputs/agent_report.json
```

Le résultat attendu de la démonstration sans clés est un blocage, non un signal à suivre. Ne pas changer le drapeau synthetic pour contourner ce blocage. Les essais réels des fournisseurs et du broker n'ont pas été validés par les tests mockés.

## Cycle de vie

```mermaid
stateDiagram-v2
    [*] --> Hypothese
    Hypothese --> Implementation
    Implementation --> Tests
    Tests --> Implementation: échec
    Tests --> Recherche: propriétés vérifiées
    Recherche --> Hypothese: résultat non robuste
    Recherche --> Revue: résultats documentés
    Revue --> Bloque: données synthétiques ou contrôle négatif
    Revue --> Paper: préflight et décision humaine distincte
    Paper --> Rapprochement
    Rapprochement --> Revue
```

Le dépôt n'active pas de trading live. Un connecteur paper est un environnement distinct; son usage réel exige les autorisations, les contrôles et les données de l'opérateur. Le code QuantConnect est un exemple séparé, pas une compilation LEAN certifiée.

## Comprendre GitHub

main contient les fichiers intégrés. Une pull request propose une modification; un commit identifie une version; Actions exécute les tests et construit les documents; un artifact contient les fichiers générés pour un run donné. Un build réussi ne prouve pas qu'un pricer soit calibré ou qu'un robot fonctionne en production.

[Suivant : ateliers corrigés](08-workshops.md) · [Sommaire](README.md)
