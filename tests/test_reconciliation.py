"""Source-to-target reconciliation: the loaded master data must match the source extract."""
import pandas as pd

from dq import loaders
from dq.checks import reconcile_keys


def test_customers_reconcile_with_source_system():
    source = loaders.source_system_customers()
    target = loaders.customers()
    result = reconcile_keys(source, target, "customer_id")

    assert result.matches, (
        f"reconciliation failed — counts {result.source_count} vs {result.target_count}, "
        f"missing_in_target={result.missing_in_target}, extra_in_target={result.extra_in_target}"
    )


def test_check_detects_reconciliation_gaps():
    source = pd.DataFrame({"customer_id": ["C1", "C2", "C3"]})
    target = pd.DataFrame({"customer_id": ["C1", "C2", "C4"]})
    result = reconcile_keys(source, target, "customer_id")

    assert not result.matches
    assert result.missing_in_target == {"C3"}
    assert result.extra_in_target == {"C4"}
