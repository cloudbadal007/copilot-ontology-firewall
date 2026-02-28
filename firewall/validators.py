"""
Validators for entity, state, and authorization checks.

Each validator is a focused module used by OntologyFirewall.validate().
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from firewall.auth_rules import check_authorization
from firewall.state_machine import get_valid_transitions, is_valid_transition

if TYPE_CHECKING:
    from rdflib import Graph

logger = logging.getLogger(__name__)

# OWL/RDFS class URIs for entity type lookup
OWL_CLASS = "http://www.w3.org/2002/07/owl#Class"
RDFS_CLASS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
RDFS_SUBCLASS = "http://www.w3.org/2000/01/rdf-schema#subClassOf"


def validate_entity(graph: Graph, entity_type: str) -> tuple[bool, str | None]:
    """
    Validate that the entity type is formally defined in the OWL ontology.

    Checks for direct class definition or subclass relationship. Entity type
    is matched case-sensitively against local names in the ontology.

    Args:
        graph: Loaded RDF graph (ontology).
        entity_type: Entity type string (e.g., Contract, VendorContract).

    Returns:
        Tuple of (is_valid, rejection_reason). rejection_reason is None if valid.
    """
    if not entity_type or not isinstance(entity_type, str):
        return False, "Entity type cannot be empty. A valid entity type is required."

    entity_type = entity_type.strip()
    if not entity_type:
        return False, "Entity type cannot be empty. A valid entity type is required."

    # Find all classes and subclasses by local name
    valid_types: set[str] = set()

    for s, p, o in graph:
        p_str = str(p) if p else ""
        s_str = str(s) if s else ""
        o_str = str(o) if o else ""

        # Subject is a class (rdf:type owl:Class)
        if p_str == RDFS_CLASS and o_str == OWL_CLASS:
            local = _local_name(s_str)
            if local:
                valid_types.add(local)

        # Subclass relationship: subject subClassOf object
        if p_str == RDFS_SUBCLASS:
            local_subj = _local_name(s_str)
            local_obj = _local_name(o_str)
            if local_subj:
                valid_types.add(local_subj)
            if local_obj:
                valid_types.add(local_obj)

    if not valid_types:
        return (
            False,
            "Ontology contains no entity type definitions. Cannot validate entity type.",
        )

    if entity_type in valid_types:
        logger.info("Entity validation passed: %s", entity_type)
        return True, None

    return (
        False,
        f"Entity type '{entity_type}' is not defined in the ontology. "
        f"Valid types: {', '.join(sorted(valid_types))}.",
    )


def _local_name(uri: str) -> str | None:
    """Extract local name from URI (part after # or last /)."""
    if not uri:
        return None
    if "#" in uri:
        return uri.split("#")[-1]
    if "/" in uri:
        return uri.split("/")[-1]
    return uri


def validate_state_transition(
    entity_type: str, current_state: str | None, action: str
) -> tuple[bool, str | None, list[str]]:
    """
    Validate that the state transition is allowed by the state machine.

    Args:
        entity_type: OWL entity type.
        current_state: Current lifecycle state (None for new entities).
        action: Action to perform.

    Returns:
        Tuple of (is_valid, rejection_reason, allowed_actions).
        allowed_actions is the list of valid actions from current state (for error messages).
    """
    is_valid, reason = is_valid_transition(entity_type, current_state, action)
    allowed = get_valid_transitions(entity_type, current_state)
    if is_valid:
        logger.info(
            "State validation passed: %s %s -> %s",
            entity_type,
            current_state,
            action,
        )
    return is_valid, reason, allowed


def validate_authorization(
    user_role: str, action: str, entity_value: float | None
) -> tuple[bool, str | None]:
    """
    Validate that the user's role is authorized to perform the action.

    Applies value thresholds for approve/execute. Uses role hierarchy
    for inherited permissions.

    Args:
        user_role: Role of the user.
        action: Action to perform.
        entity_value: Monetary value (for threshold checks).

    Returns:
        Tuple of (is_authorized, rejection_reason). rejection_reason is None if authorized.
    """
    is_authorized, reason = check_authorization(user_role, action, entity_value)
    if is_authorized:
        logger.info("Auth validation passed: %s can %s", user_role, action)
    return is_authorized, reason
