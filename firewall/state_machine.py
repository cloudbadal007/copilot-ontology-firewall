"""
State machine definitions for contract and HR entity lifecycle.

Defines valid state transitions per entity type. Used by the state validator
to ensure AI agents only request transitions that are semantically valid.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

# Contract states (matches ontology)
CONTRACT_STATES = {
    "Draft",
    "InReview",
    "ReviewComplete",
    "Approved",
    "Executed",
    "Rejected",
    "Archived",
}

# Terminal states: no further actions allowed
TERMINAL_STATES = {"Executed", "Rejected", "Archived"}

# Null/None state: entity not yet created
NULL_STATE = None

# Valid transitions: (current_state, action) -> next_state
# Format: (current_state, action): next_state
CONTRACT_TRANSITIONS: dict[tuple[Any, str], Any] = {
    # From null (create)
    (NULL_STATE, "create"): "Draft",
    # From Draft
    ("Draft", "submit"): "InReview",
    ("Draft", "archive"): "Archived",
    # From InReview
    ("InReview", "complete_review"): "ReviewComplete",
    ("InReview", "reject"): "Rejected",
    ("InReview", "archive"): "Archived",
    # From ReviewComplete
    ("ReviewComplete", "approve"): "Approved",
    ("ReviewComplete", "reject"): "Rejected",
    ("ReviewComplete", "archive"): "Archived",
    # From Approved
    ("Approved", "execute"): "Executed",
    ("Approved", "void"): "Archived",
    ("Approved", "archive"): "Archived",
    # Terminal states have no outgoing transitions
}

# VendorContract-specific: inherits Contract, no extra transitions for now
# Subtypes fall back to parent (Contract) if not defined
ENTITY_STATE_MACHINES: dict[str, dict[tuple[Any, str], Any]] = {
    "Contract": CONTRACT_TRANSITIONS,
    "VendorContract": CONTRACT_TRANSITIONS,
    "ServiceAgreement": CONTRACT_TRANSITIONS,
    "NDA": CONTRACT_TRANSITIONS,
}


def get_valid_transitions(
    entity_type: str, current_state: str | None
) -> list[str]:
    """
    Return list of actions valid from the given state for the entity type.

    Args:
        entity_type: OWL entity type (e.g., Contract, VendorContract).
        current_state: Current lifecycle state, or None for new entities.

    Returns:
        List of action strings that are valid from this state.
    """
    transitions = ENTITY_STATE_MACHINES.get(
        entity_type, ENTITY_STATE_MACHINES.get("Contract", CONTRACT_TRANSITIONS)
    )
    valid = [
        action
        for (state, action), _ in transitions.items()
        if state == current_state
    ]
    return sorted(valid)


def get_next_state(
    entity_type: str, current_state: str | None, action: str
) -> str | None:
    """
    Get the next state after applying the action from current state.

    Returns None if the transition is invalid.
    """
    if not action or not isinstance(action, str) or not action.strip():
        return None
    action = action.strip()
    transitions = ENTITY_STATE_MACHINES.get(
        entity_type, ENTITY_STATE_MACHINES.get("Contract", CONTRACT_TRANSITIONS)
    )
    key = (current_state, action)
    return transitions.get(key)


def is_valid_transition(
    entity_type: str, current_state: str | None, action: str
) -> tuple[bool, str | None]:
    """
    Check if a state transition is valid.

    Args:
        entity_type: OWL entity type.
        current_state: Current state (None for new entities).
        action: Action to perform.

    Returns:
        Tuple of (is_valid, rejection_reason). rejection_reason is None if valid.
    """
    if not action or not isinstance(action, str) or not action.strip():
        return False, "Action cannot be empty."

    action = action.strip()

    # Null state: only 'create' is valid
    if current_state is None:
        if action == "create":
            return True, None
        return (
            False,
            "No valid actions from null state except 'create'. The entity does not exist yet.",
        )

    # Terminal states: no further actions
    if current_state in TERMINAL_STATES:
        return (
            False,
            f"Entity is in terminal state '{current_state}'. No further actions are allowed.",
        )

    transitions = ENTITY_STATE_MACHINES.get(
        entity_type, ENTITY_STATE_MACHINES.get("Contract", CONTRACT_TRANSITIONS)
    )

    key = (current_state, action)
    if key in transitions:
        return True, None

    valid_actions = get_valid_transitions(entity_type, current_state)
    return (
        False,
        f"Invalid transition: action '{action}' is not allowed from state '{current_state}'. "
        f"Valid actions: {', '.join(valid_actions) or 'none'}.",
    )
