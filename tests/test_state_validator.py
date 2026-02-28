"""Tests for state validator - state machine transition checks."""

import pytest

from firewall.state_machine import get_valid_transitions, is_valid_transition


def test_valid_transitions_pass_for_each_state():
    """All valid transitions pass for each state."""
    valid_pairs = [
        (None, "create"),
        ("Draft", "submit"),
        ("Draft", "archive"),
        ("InReview", "complete_review"),
        ("InReview", "reject"),
        ("InReview", "archive"),
        ("ReviewComplete", "approve"),
        ("ReviewComplete", "reject"),
        ("ReviewComplete", "archive"),
        ("Approved", "execute"),
        ("Approved", "void"),
        ("Approved", "archive"),
    ]
    for state, action in valid_pairs:
        ok, reason = is_valid_transition("Contract", state, action)
        assert ok, f"{state} -> {action} should pass: {reason}"


def test_draft_cannot_be_approved_directly():
    """Draft cannot be approved directly (skipping InReview)."""
    ok, reason = is_valid_transition("Contract", "Draft", "approve")
    assert not ok
    assert "approve" in reason or "Invalid" in reason
    assert "submit" in reason or "Valid actions" in reason


def test_approved_contract_cannot_be_re_approved():
    """Approved contract cannot be re-approved."""
    ok, reason = is_valid_transition("Contract", "Approved", "approve")
    assert not ok
    assert "approve" in reason or "Invalid" in reason


def test_null_state_only_allows_create():
    """Null state only allows 'create' action."""
    ok, _ = is_valid_transition("Contract", None, "create")
    assert ok
    ok, reason = is_valid_transition("Contract", None, "submit")
    assert not ok
    assert "create" in reason or "null" in reason.lower()


def test_terminal_states_block_further_actions():
    """Terminal states (Executed, Archived) block further actions."""
    for state in ["Executed", "Archived", "Rejected"]:
        ok, reason = is_valid_transition("Contract", state, "approve")
        assert not ok
        assert "terminal" in reason.lower() or "No further" in reason


def test_invalid_action_string_fails_gracefully():
    """Invalid action string fails gracefully."""
    ok, reason = is_valid_transition("Contract", "Draft", "invalid_action")
    assert not ok
    assert "invalid_action" in reason or "Valid actions" in reason


def test_vendor_contract_specific_actions_work():
    """VendorContract-specific actions work (inherits Contract transitions)."""
    ok, _ = is_valid_transition("VendorContract", "Draft", "submit")
    assert ok
    ok, _ = is_valid_transition("VendorContract", "Approved", "execute")
    assert ok


def test_parent_type_fallback_when_subtype_not_in_state_machine():
    """Parent type fallback works when subtype not explicitly in state machine."""
    # ServiceAgreement uses Contract transitions
    ok, _ = is_valid_transition("ServiceAgreement", "ReviewComplete", "approve")
    assert ok


def test_allowed_actions_list_returned_on_failure():
    """Allowed actions list is returned on failure."""
    from firewall.validators import validate_state_transition

    ok, reason, allowed = validate_state_transition("Contract", "Draft", "invalid")
    assert not ok
    assert "submit" in allowed or "archive" in allowed
    assert len(allowed) >= 1


def test_empty_action_string_fails():
    """Empty action string fails."""
    ok, reason = is_valid_transition("Contract", "Draft", "")
    assert not ok
    assert "empty" in reason.lower() or "required" in reason.lower()
