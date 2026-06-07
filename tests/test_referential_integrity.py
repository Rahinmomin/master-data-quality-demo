"""Referential integrity: foreign keys must resolve to a parent row."""
import pandas as pd

from dq import loaders
from dq.checks import orphan_rows


def test_every_customer_site_exists():
    customers, sites = loaders.customers(), loaders.sites()
    orphans = orphan_rows(customers, "site_id", sites, "site_id")
    assert orphans.empty, f"customers reference unknown site_id(s): {list(orphans['site_id'].unique())}"


def test_check_detects_orphan_foreign_key():
    child = pd.DataFrame({"id": [1, 2], "site_id": ["S001", "S999"]})
    parent = pd.DataFrame({"site_id": ["S001", "S002"]})
    orphans = orphan_rows(child, "site_id", parent, "site_id")
    assert list(orphans["site_id"]) == ["S999"]
