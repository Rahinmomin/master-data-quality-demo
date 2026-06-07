"""Loads the synthetic master-data CSVs into pandas DataFrames."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / f"{name}.csv", dtype=str).pipe(_coerce)


def _coerce(df: pd.DataFrame) -> pd.DataFrame:
    if "price" in df.columns:
        df["price"] = pd.to_numeric(df["price"], errors="coerce")
    if "active" in df.columns:
        df["active"] = df["active"].map({"true": True, "false": False})
    return df


def customers() -> pd.DataFrame:
    return load("customers")


def products() -> pd.DataFrame:
    return load("products")


def sites() -> pd.DataFrame:
    return load("sites")


def source_system_customers() -> pd.DataFrame:
    return load("source_system_customers")
