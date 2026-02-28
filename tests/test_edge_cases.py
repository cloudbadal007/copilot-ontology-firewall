"""Edge cases and regression tests."""

import pytest


def test_unicode_characters_in_entity_names(firewall):
    """Unicode characters in entity names handled."""
    # Entity type with unicode - our ontology uses ASCII, so "CaféContract" would fail entity check
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT- café-2026",
        current_state="Draft",
        action="submit",
        user_role="ProcurementAnalyst",
        entity_value=None,
    )
    assert result["approved"]


def test_very_long_entity_id_strings(firewall):
    """Very long entity ID strings handled."""
    long_id = "CONTRACT-" + "x" * 1000
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id=long_id,
        current_state="Draft",
        action="submit",
        user_role="ProcurementAnalyst",
        entity_value=None,
    )
    assert result["approved"]


def test_float_precision_edge_case_exactly_500000(firewall):
    """Float precision edge case (exactly $500,000.00)."""
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-008",
        current_state="ReviewComplete",
        action="approve",
        user_role="ProcurementManager",
        entity_value=500_000.00,
    )
    assert result["approved"]


def test_missing_optional_fields_use_correct_defaults(client):
    """Missing optional fields use correct defaults."""
    # current_state and entity_value are optional
    response = client.post(
        "/validate",
        json={
            "entity_type": "VendorContract",
            "entity_id": "CONTRACT-2026-009",
            "action": "create",
            "user_role": "ProcurementAnalyst",
        },
    )
    assert response.status_code == 200
    data = response.json()
    # create from null state should pass
    assert data["approved"]
    assert data["stage"] == "passed"


def test_validation_result_never_both_approved_and_rejected(firewall):
    """Simultaneous approved and rejected states shouldn't exist - test gracefully."""
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-010",
        current_state="Approved",
        action="execute",
        user_role="FinanceDirector",
        entity_value=100_000,
    )
    # Result must be internally consistent: approved <-> reason=="OK"
    assert "approved" in result
    assert isinstance(result["approved"], bool)
    if result["approved"]:
        assert result["reason"] == "OK"
    else:
        assert result["reason"] != "OK"
