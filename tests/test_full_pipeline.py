"""End-to-end pipeline tests for the full validation flow."""

import pytest


def test_vendor_contract_production_incident_blocked_at_entity_check(firewall):
    """The vendor contract production incident is blocked at entity check."""
    # Scenario: Agent tries to approve a "VendorAgreement" (typo/wrong type)
    # that matches keywords but not ontology - blocked at entity stage
    result = firewall.validate(
        entity_type="VendorAgreement",  # Wrong - should be VendorContract
        entity_id="CONTRACT-2026-001",
        current_state="ReviewComplete",
        action="approve",
        user_role="FinanceDirector",
        entity_value=1_800_000,
    )
    assert not result["approved"]
    assert result["stage"] == "entity"
    assert "VendorAgreement" in result["reason"] or "not defined" in result["reason"]


def test_valid_approval_passes_all_three_checks(firewall):
    """Valid approval passes all three checks."""
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-002",
        current_state="ReviewComplete",
        action="approve",
        user_role="FinanceDirector",
        entity_value=1_000_000,
    )
    assert result["approved"]
    assert result["stage"] == "passed"
    assert result["reason"] == "OK"


def test_failure_at_entity_check_does_not_run_further_checks(firewall):
    """Failure at entity check does not run further checks (fail-fast)."""
    result = firewall.validate(
        entity_type="InvalidEntity",
        entity_id="X",
        current_state="Draft",
        action="submit",
        user_role="ProcurementAnalyst",
        entity_value=None,
    )
    assert not result["approved"]
    assert result["stage"] == "entity"
    # State and auth were not evaluated


def test_failure_at_state_check_does_not_run_auth_check(firewall):
    """Failure at state check does not run auth check (fail-fast)."""
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="X",
        current_state="Draft",
        action="approve",  # Invalid: can't approve from Draft
        user_role="FinanceDirector",
        entity_value=100_000,
    )
    assert not result["approved"]
    assert result["stage"] == "state"
    # Auth was not evaluated


def test_complete_happy_path_contract_approval_workflow(firewall):
    """Complete happy path for contract approval workflow."""
    # ReviewComplete -> approve -> Approved
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-003",
        current_state="ReviewComplete",
        action="approve",
        user_role="ProcurementManager",
        entity_value=400_000,
    )
    assert result["approved"]
    assert result["stage"] == "passed"


def test_complete_happy_path_contract_submission_workflow(firewall):
    """Complete happy path for contract submission workflow."""
    # Draft -> submit -> InReview
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-004",
        current_state="Draft",
        action="submit",
        user_role="ProcurementAnalyst",
        entity_value=None,
    )
    assert result["approved"]
    assert result["stage"] == "passed"


def test_concurrent_validation_requests_consistent_results(firewall):
    """Concurrent validation requests all return consistent results."""
    import concurrent.futures

    def validate():
        return firewall.validate(
            entity_type="VendorContract",
            entity_id="CONTRACT-2026-005",
            current_state="Approved",
            action="execute",
            user_role="FinanceDirector",
            entity_value=100_000,
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(lambda _: validate(), range(20)))
    for r in results:
        assert r["approved"]
        assert r["stage"] == "passed"


def test_large_entity_value_edge_case(firewall):
    """Large entity value edge case."""
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-006",
        current_state="ReviewComplete",
        action="approve",
        user_role="ProcurementManager",
        entity_value=500_000.00,  # Exactly at limit
    )
    assert result["approved"]
    # $500,000.01 should fail for Manager
    result2 = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-007",
        current_state="ReviewComplete",
        action="approve",
        user_role="ProcurementManager",
        entity_value=500_000.01,
    )
    assert not result2["approved"]
    assert result2["stage"] == "authorization"
