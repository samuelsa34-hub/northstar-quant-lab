# 12 — Laboratoire Fed, CPI, earnings : étude événementielle reproductible

## Chronologie

```mermaid
sequenceDiagram
    participant C as Consensus horodaté
    participant A as Annonce publique
    participant M as Marché
    participant R as Recherche
    C->>A: Attentes figées avant annonce
    A->>M: Décision / chiffre / communiqué
    M->>R: Taux et indice dans fenêtre d'identification
    R->>R: Signal calculé après cette fenêtre
    M->>R: Prix exécutable ultérieur puis sortie
    R->>R: Rendement net et comparaison témoin
```

Exemple fictif, en points de base : Fed attendue -50, annoncée -25; surprise +25. Proxy des anticipations de taux +8 bp, indice large -0,6% dans fenêtre : étiquette restrictive. L'action étudiée peut néanmoins monter si ses résultats ou sa guidance sont positifs. Les taux effectifs et attendus, la conférence et le communiqué ne sont pas interchangeables.

## Contrat de données

CSV d'événements : event_id, release_at, consensus_at, actual, expected, observation_at, rate_move_bp, index_move, entry_at, exit_at, asset_return, benchmark_return. Tous les timestamps exigent fuseau explicite. consensus_at < release_at <= observation_at < entry_at < exit_at. actual/expected doivent être comparables, même unité; rate_move_bp est un proxy de surprise de trajectoire, index_move et rendements en décimal. Les retours doivent provenir de prix après la fenêtre d'observation. Le code vérifie les dates fournies, pas l'authenticité des données.

Le fichier exemple est intégralement fictif. Il n'est pas un calendrier historique réel.

```bash
python -m research_math.macro_micro --csv examples/macro_events_synthetic.csv
python -m pytest -q tests/test_macro_micro.py
```

## Étude et règles

La fonction event_study groupe par étiquette issue du taux attendu et de l'indice, calcule rendement actif moins benchmark, et statistique descriptive du rendement net d'une exposition relative long actif/short benchmark à notionnels égaux (coût total fourni en bps du notionnel long). Elle ne définit pas de direction optimale ni ne sélectionne une stratégie. Pas de modèle de short, de financement ou d'inférence causale. Une étiquette peut être indéterminée pour mouvements nuls. Les sorties futures ne doivent jamais servir à la création des labels.

Pour une étude réelle : définir fenêtre et hypothèse à l'avance, séparer réunions et conférences, conserver les vintages des données, figer le consensus avant annonce, contrôler événements simultanés et sessions, utiliser prix exécutables après latence, traiter événements chevauchants et dépendance temporelle, tenir un holdout final non réutilisé. Ne pas estimer une p-value fiable avec trois réunions fictives.

## Ateliers

1. Baisse de -25 contre -50 attendue : surprise +25 bp, pas -25. Si taux attendus et actions montent, étiquette information positive, non preuve structurelle.
2. CPI +0,4% mensuel contre +0,3% : surprise +0,1 point de pourcentage. Ne pas multiplier une fois de trop.
3. Action +1,2%, benchmark +0,7%, coût total 10 bp : relatif brut +0,5%, relatif net +0,4% par unité de notionnel long.
4. Si l'annonce est à 14:00, l'observation à 14:30, et le fill à 14:15, rejeter la ligne : utilisation du futur.
5. Pour une banque, examiner marge nette d'intérêt, coût des dépôts, duration des actifs et provisions avant d'attribuer un rendement à la pente.

Les sources officielles d'annonces ne fournissent pas automatiquement les consensus historiques de marché ni les données intraday exécutables. Aucun téléchargement payant ni connexion broker n'est implémenté par ce module. Le pré-FOMC drift exige un autre protocole préannonce; ne pas utiliser ce moteur postannonce pour le prétendre testé.

[Catalogue des stratégies](11-rare-macro-micro.md) · [Sommaire](README.md)
