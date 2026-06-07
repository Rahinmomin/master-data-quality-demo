"""Completeness: mandatory columns must not be null/blank."""
import pandas as pd

from dq import loaders
from dq.checks import null_violations

CUSTOMER_MANDATORY = ["customer_id", "full_name", "email", "site_id", "country"]
PRODUCT_MANDATORY = ["product_id", "product_name", "category", "price"]
SITE_MANDATORY = ["site_id", "site_name", "country"]


def test_customers_mandatory_fields_present():
    df = loaders.customers()
    for col in CUSTOMER_MANDATORY:
        assert null_violations(df, col).empty, f"null/blank values found in customers.{col}"


def test_products_mandatory_fields_present():
    df = loaders.products()
    for col in PRODUCT_MANDATORY:
        assert null_violations(df, col).empty, f"null/blank values found in products.{col}"


def test_sites_mandatory_fields_present():
    df = loaders.sites()
    for col in SITE_MANDATORY:
        assert null_violations(df, col).empty, f"null/blank values found in sites.{col}"


def test_check_detects_missing_values():
    # Negative test: the check must catch a blank and a null.
    bad = pd.DataFrame({"customer_id": ["C1", "", None]})
    assert len(null_violations(bad, "customer_id")) == 2
