"""
Role hierarchy resolution for inherited permissions.

ProcurementAnalyst -> ProcurementManager -> FinanceDirector
LegalCounsel is a parallel role (no inheritance from procurement chain).
"""

from __future__ import annotations

import logging
from typing import Sequence

logger = logging.getLogger(__name__)

# Role inheritance: child -> parent
# ProcurementAnalyst has no parent (leaf)
# ProcurementManager inherits from ProcurementAnalyst
# FinanceDirector inherits from ProcurementManager
ROLE_HIERARCHY: dict[str, str | None] = {
    "ProcurementAnalyst": None,
    "ProcurementManager": "ProcurementAnalyst",
    "FinanceDirector": "ProcurementManager",
    "LegalCounsel": None,  # Parallel role
}


def expand_role_hierarchy(role: str) -> list[str]:
    """
    Expand a role to include all inherited roles (self + ancestors).

    Args:
        role: Role name (e.g., FinanceDirector).

    Returns:
        List of roles including self and all ancestors, e.g.
        [FinanceDirector, ProcurementManager, ProcurementAnalyst].
    """
    if not role or not isinstance(role, str):
        return []

    role = role.strip()
    if not role:
        return []

    expanded: list[str] = [role]
    current = role
    seen: set[str] = {role}

    while current in ROLE_HIERARCHY:
        parent = ROLE_HIERARCHY[current]
        if parent is None or parent in seen:
            break
        expanded.append(parent)
        seen.add(parent)
        current = parent

    return expanded


def has_role_or_ancestor(user_roles: Sequence[str], required_role: str) -> bool:
    """
    Check if the user has the required role or any ancestor that inherits it.

    Args:
        user_roles: Roles the user has (e.g., from token/context).
        required_role: Role required for the action.

    Returns:
        True if any of user_roles equals required_role or inherits from it.
    """
    for ur in user_roles:
        expanded = expand_role_hierarchy(ur)
        if required_role in expanded:
            return True
    return False
