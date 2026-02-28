"""Tests for authorization validator - RBAC with value thresholds."""

import pytest

from firewall.auth_rules import check_authorization


def test_analyst_cannot_approve_contracts():
    """Analyst cannot approve contracts."""
    ok, reason = check_authorization("ProcurementAnalyst", "approve", 100_000)
    assert not ok
    assert "Procurement Manager" in reason or "approve" in reason.lower()


def test_manager_approves_within_500k_limit():
    """Manager approves within $500K limit."""
    ok, reason = check_authorization("ProcurementManager", "approve", 450_000)
    assert ok
    assert reason is None


def test_manager_blocked_above_500k_limit():
    """Manager blocked above $500K limit."""
    ok, reason = check_authorization("ProcurementManager", "approve", 600_000)
    assert not ok
    assert "500" in reason or "500000" in reason
    assert "Finance Director" in reason or "exceeds" in reason.lower()


def test_director_approves_any_value_including_1_8m():
    """Director approves any value including $1.8M+."""
    ok, reason = check_authorization("FinanceDirector", "approve", 1_800_000)
    assert ok
    assert reason is None
    ok, reason = check_authorization("FinanceDirector", "approve", 2_300_000)
    assert ok


def test_role_inheritance_director_passes_manager_level_actions():
    """Role inheritance: Director passes Manager-level actions."""
    ok, _ = check_authorization("FinanceDirector", "approve", 450_000)
    assert ok
    ok, _ = check_authorization("FinanceDirector", "execute", 200_000)
    assert ok


def test_role_inheritance_manager_passes_analyst_level_actions():
    """Role inheritance: Manager passes Analyst-level actions."""
    ok, _ = check_authorization("ProcurementManager", "submit", 0)
    assert ok
    ok, _ = check_authorization("ProcurementManager", "create", 0)
    assert ok


def test_unknown_role_fails_with_descriptive_error():
    """Unknown role fails with descriptive error."""
    ok, reason = check_authorization("UnknownRole", "approve", 100_000)
    assert not ok
    assert "UnknownRole" in reason or "unknown" in reason.lower()
    assert "Valid roles" in reason or "recognize" in reason.lower()


def test_legal_counsel_has_separate_permissions():
    """Legal Counsel has separate permissions (not inheriting procurement chain)."""
    ok, _ = check_authorization("LegalCounsel", "complete_review", 0)
    assert ok
    ok, _ = check_authorization("LegalCounsel", "reject", 0)
    assert ok
    # Legal counsel cannot approve (procurement action)
    ok, reason = check_authorization("LegalCounsel", "approve", 100_000)
    assert not ok


def test_zero_value_entity_passes_threshold_checks():
    """Zero-value entity passes threshold checks."""
    ok, _ = check_authorization("ProcurementManager", "approve", 0)
    assert ok
    ok, _ = check_authorization("ProcurementManager", "execute", 0)
    assert ok


def test_negative_value_entity_handled_gracefully():
    """Negative value entity is handled gracefully."""
    ok, _ = check_authorization("ProcurementManager", "approve", -1000)
    # Treated as 0, should pass
    assert ok
