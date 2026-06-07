"""
Regenerate the synthetic master-data CSVs.

Deterministic (seeded) and dependency-free so anyone can reproduce the dataset.
All values are invented — there is no real or personal data here.
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

SEED = 42
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

SITES = [
    ("S001", "Riverside Bar", "North", "GB"),
    ("S002", "Harbour Kitchen", "South", "GB"),
    ("S003", "Old Town Grill", "Central", "GB"),
    ("S004", "Parkside Cafe", "North", "IE"),
]

FIRST = ["Alice", "Brian", "Chloe", "Daniel", "Ella", "Faisal", "Grace", "Henry", "Isla", "Jacob"]
LAST = ["Turner", "Hughes", "Mason", "Reed", "Brooks", "Khan", "Niamh", "Cole", "Murphy", "Stone"]

PRODUCTS = [
    ("P0001", "House Lager", "Drinks", "4.20", "true"),
    ("P0002", "Still Water", "Drinks", "1.80", "true"),
    ("P0003", "Margherita Pizza", "Food", "9.50", "true"),
    ("P0004", "Halloumi Fries", "Food", "6.00", "true"),
    ("P0005", "Espresso", "Hot Drinks", "2.40", "true"),
    ("P0006", "Flat White", "Hot Drinks", "3.10", "true"),
    ("P0007", "Seasonal Special", "Food", "11.00", "false"),
    ("P0008", "Gift Card", "Other", "25.00", "true"),
]


def write(name: str, header: list[str], rows: list[tuple]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    with open(DATA_DIR / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    random.seed(SEED)

    write("sites", ["site_id", "site_name", "region", "country"], SITES)

    customers = []
    for i in range(10):
        site = SITES[i % len(SITES)]
        site_id, country = site[0], site[3]
        first, last = FIRST[i], LAST[i]
        domain = "example.ie" if country == "IE" else "example.com"
        email = f"{first.lower()}.{last.lower()}@{domain}"
        created = f"2025-{(i // 4) + 1:02d}-{(i * 3) % 28 + 1:02d}"
        customers.append((f"C{i + 1:04d}", f"{first} {last}", email, site_id, country, created))
    write("customers",
          ["customer_id", "full_name", "email", "site_id", "country", "created_date"],
          customers)

    write("products", ["product_id", "product_name", "category", "price", "active"], PRODUCTS)

    write("source_system_customers", ["customer_id"], [(c[0],) for c in customers])

    print(f"Wrote synthetic data to {DATA_DIR}")


if __name__ == "__main__":
    main()
