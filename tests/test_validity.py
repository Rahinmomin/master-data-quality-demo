"""Validity: values must match expected formats, ranges and allowed sets."""
import pandas as pd

from dq import loaders
from dq.checks import EMAIL_RE, disallowed_values, out_of_range, regex_violations

ALLOWED_COUNTRIES = {"GB", "IE"}
ALLOWED_CATEGORIES = {"Food", "Drinks", "Hot Drinks", "Other"}


def test_customer_emails_well_formed():
    df = loaders.customers()
    assert regex_violations(df, "email", EMAIL_RE).empty


def test_customer_country_codes_allowed():
    df = loaders.customers()
    assert disallowed_values(df, "country", ALLOWED_COUNTRIES).empty


def test_product_categories_allowed():
    df = loaders.products()
    assert disallowed_values(df, "category", ALLOWED_CATEGORIES).empty


def test_product_prices_in_range():
    df = loaders.products()
    # prices should be positive and within a sane retail bound
    assert out_of_range(df, "price", minimum=0.01, maximum=1000).empty


def test_checks_detect_invalid_values():
    emails = pd.DataFrame({"email": ["good@example.com", "no-at-symbol", "also@bad"]})
    assert len(regex_violations(emails, "email", EMAIL_RE)) == 2

    prices = pd.DataFrame({"price": [5.0, -1.0, 0.0]})
    assert len(out_of_range(prices, "price", minimum=0.01)) == 2

    countries = pd.DataFrame({"country": ["GB", "US"]})
    assert list(disallowed_values(countries, "country", ALLOWED_COUNTRIES)["country"]) == ["US"]
