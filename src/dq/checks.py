"""
Reusable, engine-agnostic data-quality checks.

Each function returns the *violating* rows (a DataFrame) or a small result object, so a
test can simply assert the result is empty / as expected. Keeping checks as pure functions
makes them easy to unit-test against known-bad inputs and to reuse across datasets.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd


# --- Completeness -----------------------------------------------------------------

def null_violations(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Rows where a mandatory column is null or blank."""
    col = df[column]
    is_blank = col.isna() | (col.astype(str).str.strip() == "")
    return df[is_blank]


# --- Uniqueness / duplicates ------------------------------------------------------

def duplicate_keys(df: pd.DataFrame, columns: list[str] | str) -> pd.DataFrame:
    """Rows that share a (composite) business/primary key with another row."""
    cols = [columns] if isinstance(columns, str) else columns
    return df[df.duplicated(subset=cols, keep=False)].sort_values(cols)


def is_unique(df: pd.DataFrame, columns: list[str] | str) -> bool:
    return duplicate_keys(df, columns).empty


# --- Referential integrity --------------------------------------------------------

def orphan_rows(child: pd.DataFrame, child_col: str,
                parent: pd.DataFrame, parent_col: str) -> pd.DataFrame:
    """Child rows whose foreign key has no matching parent key."""
    valid = set(parent[parent_col].dropna())
    return child[~child[child_col].isin(valid)]


# --- Validity ---------------------------------------------------------------------

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def regex_violations(df: pd.DataFrame, column: str, pattern: re.Pattern) -> pd.DataFrame:
    """Rows whose column value does not match the expected pattern."""
    return df[~df[column].astype(str).apply(lambda v: bool(pattern.match(v)))]


def disallowed_values(df: pd.DataFrame, column: str, allowed: set) -> pd.DataFrame:
    """Rows whose value is not in the allowed set (e.g. country codes, categories)."""
    return df[~df[column].isin(allowed)]


def out_of_range(df: pd.DataFrame, column: str,
                 minimum: float | None = None, maximum: float | None = None) -> pd.DataFrame:
    """Rows whose numeric value falls outside [minimum, maximum]."""
    mask = pd.Series(False, index=df.index)
    if minimum is not None:
        mask |= df[column] < minimum
    if maximum is not None:
        mask |= df[column] > maximum
    return df[mask]


# --- Source-to-target reconciliation ---------------------------------------------

@dataclass
class ReconResult:
    source_count: int
    target_count: int
    missing_in_target: set
    extra_in_target: set

    @property
    def matches(self) -> bool:
        return (self.source_count == self.target_count
                and not self.missing_in_target
                and not self.extra_in_target)


def reconcile_keys(source: pd.DataFrame, target: pd.DataFrame, key: str) -> ReconResult:
    """Compare key sets and counts between a source extract and the target table."""
    s, t = set(source[key]), set(target[key])
    return ReconResult(
        source_count=len(source),
        target_count=len(target),
        missing_in_target=s - t,
        extra_in_target=t - s,
    )
