# 00 — Installer et comprendre le logiciel

## 1. Installer sur Mac

Installer Git et Python 3.11 (ou version compatible indiquée dans pyproject.toml). Dans Terminal :

```bash
git clone https://github.com/samuelsa34-hub/northstar-quant-lab.git
cd northstar-quant-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python main.py
```

Si le dépôt est déjà cloné, utiliser git pull dans un arbre de travail propre. Ne pas écraser des modifications locales. Pour vérifier Tkinter : python -m tkinter. Si la fenêtre ne s'ouvre pas, utiliser une distribution Python avec Tk ou le mode terminal.

## 2. Les huit onglets

| Onglet | Action | Résultat |
|---|---|---|
| Backtesting | Choisir Price momentum, cliquer Lancer | Courbe de capital et métriques train/holdout |
| Pricing options | Entrer spot, strike, taux, maturité, vol | BSM, CRR, Monte Carlo, Greeks |
| Structures options | Choisir Long straddle ou Iron condor | Profil de P&L à l'échéance |
| Taux & FX | Saisir coupon et rendement | Prix obligataire, duration, DV01 |
| Dérivés avancés | Choisir Curve bootstrap ou Delta hedge | Courbe, scénarios, histogrammes ou prix |
| Risque | Optimiser minimum variance | Poids estimés, volatilité |
| Cours | Choisir une fiche | Objectif, formule, règles, limites |
| Auteur | Lire le projet | Références et positionnement |

Ne pas confondre prix théorique d'option, payoff futur et historique d'un backtest. L'interface ne passe pas d'ordre.

## 3. Sans interface graphique

```bash
python -m quantlab list
python -m quantlab course 'Pairs trading'
python -m quantlab course 'Black-76'
python -m quantlab backtest 'Price momentum'
mkdir -p outputs
python research_all.py --output outputs/desktop
python -m research_math.run --output outputs/math.json
python -m research_math.gui
python examples/derivatives_demo.py
```

Les résultats de research_all contiennent les paramètres, une empreinte des données transformées, les métriques et les séries de capital du holdout. Les expériences mathématiques produisent un JSON. Ne pas utiliser des identifiants réels pour cette démonstration.

## 4. Importer des données

quantlab : CSV large avec première colonne date, puis une colonne par actif. Les prix doivent être complets, finis, strictement positifs; les dates uniques et croissantes. Exemple fictif :

```csv
date,AAA,BBB
2025-01-02,100,50
2025-01-03,101,49
2025-01-06,102,51
```

Ce mini-échantillon illustre le format mais ne suffit pas aux longues fenêtres des stratégies. Le moteur northstar accepte un CSV OHLCV différent; voir le [README racine](../../README.md). Les deux moteurs n'ont pas la même convention de fill.

## 5. Récupérer les documents

Dans GitHub : Actions → choisir un run réussi → Artifacts → télécharger northstar-desktop-research-and-courses ou northstar-documentation. Les artefacts peuvent expirer. Pour les régénérer :

```bash
python -m pip install -r requirements-desktop.txt
python scripts/build_docs.py
python scripts/build_quantlab_docs.py
```

Les sources restent disponibles dans le dépôt. Une archive de cours précédemment livrée n'est pas nécessairement reproduite à l'octet près.

[Suivant : fondations](01-foundations.md) · [Sommaire](README.md)
