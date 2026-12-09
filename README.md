# Analyse des ventes

Projet portfolio Data réalisé par **Anass El Mekkaoui**.

Le projet charge un fichier CSV de ventes fictives dans SQLite, exécute des requêtes SQL et produit des indicateurs de performance commerciale. Il utilise uniquement la bibliothèque standard Python.

## Indicateurs produits

- Chiffre d'affaires total.
- Nombre de commandes et panier moyen.
- Chiffre d'affaires par catégorie, région et mois.
- Produits les plus vendus en valeur.

## Lancement

```bash
python3 src/analysis.py
```

Par défaut, le script lit `data/sales.csv`, crée `build/sales.db` et écrit le rapport dans `build/report.json`. Les chemins peuvent être modifiés :

```bash
python3 src/analysis.py --csv data/sales.csv --db build/sales.db --output build/report.json
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Structure

```text
data/sales.csv       Données fictives d'exemple
src/analysis.py      Chargement SQLite et requêtes KPI
tests/               Tests unitaires
build/               Base et rapport générés (ignorés par Git)
```
