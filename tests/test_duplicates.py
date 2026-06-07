"""Duplicate detection: no two customer records should describe the same person."""
import pandas as pd

from dq import loaders
from dq.checks import duplicate_keys


def test_no_duplicate_customers_by_name_and_site():
    df = loaders.customers()
    dupes = duplicate_keys(df, ["full_name", "site_id"])
    assert dupes.empty, "potential duplicate customer records found"


def test_check_detects_composite_duplicates():
    bad = pd.DataFrame({
        "full_name": ["Alice Turner", "Alice Turner", "Brian Hughes"],
        "site_id": ["S001", "S001", "S002"],
    })
    dupes = duplicate_keys(bad, ["full_name", "site_id"])
    assert len(dupes) == 2
