"""
Authorization rules for role-based access control with value thresholds.

Defines which roles can perform which actions and at what monetary thresholds.
"""

from __future__ import annotations

import logging
from typing import Any

from firewall.role_hierarchy import expand_role_hierarchy

logger = logging.getLogger(__name__)

# Thresholds in USD
APPROVE_THRESHOLD_PROCUREMENT_MANAGER = 500_000.0
EXECUTE_THRESHOLD_PROCUREMENT_MANAGER = 250_000.0

# Actions that require value threshold checks
VALUE_SENSITIVE_ACTIONS = {"approve", "execute"}

# Actions only FinanceDirector can perform
DIRECTOR_ONLY_ACTIONS = {"void"}

# Actions LegalCounsel can perform (separate from procurement chain)
LEGAL_COUNSEL_ACTIONS = {"complete_review", "reject"}

# Roles that can approve (with thresholds)
APPROVE_ROLES = {"ProcurementManager", "FinanceDirector"}

# Roles that can execute (with thresholds)
EXECUTE_ROLES = {"ProcurementManager", "FinanceDirector"}


def check_authorization(
    user_role: str, action: str, entity_value: float | None
) -> tuple[bool, str | None]:
    """
    Check if the user's role is authorized to perform the action at the given value.

    Args:
        user_role: Role of the user (e.g., ProcurementManager).
        action: Action to perform (e.g., approve, execute).
        entity_value: Monetary value of the entity (e.g., contract value). None treated as 0.

    Returns:
        Tuple of (is_authorized, rejection_reason). rejection_reason is None if authorized.
    """
    if not user_role or not isinstance(user_role, str) or not user_role.strip():
        return False, "User role cannot be empty. Authorization cannot be determined."

    user_role = user_role.strip()
    action = action.strip().lower() if action else ""

    # Handle negative values
    value = entity_value if entity_value is not None else 0.0
    try:
        value = float(value)
    except (TypeError, ValueError):
        value = 0.0
    if value < 0:
        value = 0.0  # Treat negative as 0 for threshold checks

    expanded_roles = expand_role_hierarchy(user_role)

    # Director-only actions
    if action in DIRECTOR_ONLY_ACTIONS:
        if "FinanceDirector" in expanded_roles:
            return True, None
        return (
            False,
            f"Only Finance Director can perform action '{action}'. Your role '{user_role}' is not authorized.",
        )

    # Legal counsel actions (separate chain)
    if action in LEGAL_COUNSEL_ACTIONS:
        if "LegalCounsel" in expanded_roles:
            return True, None
        if "FinanceDirector" in expanded_roles or "ProcurementManager" in expanded_roles:
            # Some orgs allow managers to reject; we allow inherited roles
            return True, None
        return (
            False,
            f"Action '{action}' requires Legal Counsel or equivalent approval authority. "
            f"Your role '{user_role}' is not authorized.",
        )

    # Approve: ProcurementManager up to $500K, FinanceDirector any value
    if action == "approve":
        if "FinanceDirector" in expanded_roles:
            return True, None
        if "ProcurementManager" in expanded_roles:
            if value <= APPROVE_THRESHOLD_PROCUREMENT_MANAGER:
                return True, None
            return (
                False,
                f"Procurement Manager can only approve contracts up to ${APPROVE_THRESHOLD_PROCUREMENT_MANAGER:,.0f}. "
                f"Contract value ${value:,.2f} exceeds your authorization limit. "
                "Finance Director approval is required.",
            )
        return (
            False,
            f"Your role '{user_role}' cannot approve contracts. "
            "Procurement Manager or Finance Director approval is required.",
        )

    # Execute: ProcurementManager up to $250K, FinanceDirector any value
    if action == "execute":
        if "FinanceDirector" in expanded_roles:
            return True, None
        if "ProcurementManager" in expanded_roles:
            if value <= EXECUTE_THRESHOLD_PROCUREMENT_MANAGER:
                return True, None
            return (
                False,
                f"Procurement Manager can only execute contracts up to ${EXECUTE_THRESHOLD_PROCUREMENT_MANAGER:,.0f}. "
                f"Contract value ${value:,.2f} exceeds your authorization limit. "
                "Finance Director must execute.",
            )
        return (
            False,
            f"Your role '{user_role}' cannot execute contracts. "
            "Procurement Manager or Finance Director authorization is required.",
        )

    # Other actions: allow if role is in hierarchy (Analyst can submit, etc.)
    # Actions like create, submit, archive are generally allowed for procurement roles
    if any(r in expanded_roles for r in ["ProcurementAnalyst", "ProcurementManager", "FinanceDirector"]):
        return True, None

    # Unknown role
    return (
        False,
        f"Unknown role '{user_role}'. Authorization rules do not recognize this role. "
        "Valid roles: ProcurementAnalyst, ProcurementManager, FinanceDirector, LegalCounsel.",
    )
