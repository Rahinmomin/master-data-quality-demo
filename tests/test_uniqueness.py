"""Uniqueness: primary/business keys must be unique."""
import pandas as pd

from dq import loaders
from dq.checks import duplicate_keys, is_unique


def test_customer_id_is_unique():
    assert is_unique(loaders.customers(), "customer_id")


def test_product_id_is_unique():
    assert is_unique(loaders.products(), "product_id")


def test_site_id_is_unique():
    assert is_unique(loaders.sites(), "site_id")


def test_customer_email_is_unique():
    # Email is a natural business key — duplicates usually mean a bad merge.
    assert is_unique(loaders.customers(), "email")


def test_check_detects_duplicate_keys():
    bad = pd.DataFrame({"customer_id": ["C1", "C1", "C2"]})
    dupes = duplicate_keys(bad, "customer_id")
    assert set(dupes["customer_id"]) == {"C1"}
    assert len(dupes) == 2
