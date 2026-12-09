"""Charge des ventes CSV dans SQLite et calcule des KPI avec SQL."""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from pathlib import Path


def load_sales(connection: sqlite3.Connection, csv_path: Path) -> int:
    connection.execute("DROP TABLE IF EXISTS sales")
    connection.execute(
        """
        CREATE TABLE sales (
            order_id INTEGER PRIMARY KEY,
            order_date TEXT NOT NULL,
            region TEXT NOT NULL,
            category TEXT NOT NULL,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL
        )
        """
    )
    with csv_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    connection.executemany(
        """
        INSERT INTO sales VALUES
        (:order_id, :order_date, :region, :category, :product, :quantity, :unit_price)
        """,
        rows,
    )
    connection.commit()
    return len(rows)


def grouped_revenue(connection: sqlite3.Connection, column: str) -> dict[str, float]:
    allowed = {"category", "region"}
    if column not in allowed:
        raise ValueError(f"Colonne non autorisée : {column}")
    rows = connection.execute(
        f"""
        SELECT {column}, ROUND(SUM(quantity * unit_price), 2)
        FROM sales GROUP BY {column} ORDER BY 2 DESC
        """
    ).fetchall()
    return {name: value for name, value in rows}


def compute_kpis(connection: sqlite3.Connection) -> dict:
    total, orders, average = connection.execute(
        """
        SELECT ROUND(SUM(quantity * unit_price), 2),
               COUNT(*),
               ROUND(AVG(quantity * unit_price), 2)
        FROM sales
        """
    ).fetchone()
    monthly = connection.execute(
        """
        SELECT strftime('%Y-%m', order_date),
               ROUND(SUM(quantity * unit_price), 2)
        FROM sales GROUP BY 1 ORDER BY 1
        """
    ).fetchall()
    products = connection.execute(
        """
        SELECT product, SUM(quantity), ROUND(SUM(quantity * unit_price), 2)
        FROM sales GROUP BY product ORDER BY 3 DESC LIMIT 5
        """
    ).fetchall()
    return {
        "chiffre_affaires_total": total,
        "nombre_commandes": orders,
        "panier_moyen": average,
        "chiffre_affaires_par_categorie": grouped_revenue(connection, "category"),
        "chiffre_affaires_par_region": grouped_revenue(connection, "region"),
        "chiffre_affaires_par_mois": dict(monthly),
        "meilleurs_produits": [
            {"produit": p, "quantite": q, "chiffre_affaires": revenue}
            for p, q, revenue in products
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyse des ventes avec SQLite")
    parser.add_argument("--csv", type=Path, default=Path("data/sales.csv"))
    parser.add_argument("--db", type=Path, default=Path("build/sales.db"))
    parser.add_argument("--output", type=Path, default=Path("build/report.json"))
    args = parser.parse_args()

    args.db.parent.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db) as connection:
        count = load_sales(connection, args.csv)
        report = compute_kpis(connection)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{count} ventes chargées dans {args.db}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Rapport écrit dans {args.output}")


if __name__ == "__main__":
    main()
