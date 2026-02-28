"""
Core OntologyFirewall class - three-stage semantic validation for AI agents.

Prevents Microsoft Copilot agents from executing semantically invalid,
unauthorized, or state-violating actions in enterprise systems.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from rdflib import Graph

from firewall.auth_rules import check_authorization
from firewall.state_machine import get_valid_transitions
from firewall.validators import (
    validate_authorization,
    validate_entity,
    validate_state_transition,
)

logger = logging.getLogger(__name__)


class OntologyFirewall:
    """
    Production-grade ontology firewall for semantic validation of AI agent actions.

    Validates in three stages (fail-fast):
    1. Entity: Is the entity type defined in the OWL ontology?
    2. State: Is the requested state transition valid?
    3. Authorization: Is the user's role permitted to perform the action at this value?
    """

    def __init__(self, ontology_path: str | None = None) -> None:
        """
        Initialize the firewall with an OWL ontology.

        Args:
            ontology_path: Path to OWL file (Turtle or RDF/XML).
                Defaults to ONTOLOGY_PATH env var or ontology/enterprise_contracts.ttl.
        """
        path = ontology_path or os.environ.get(
            "ONTOLOGY_PATH", "ontology/enterprise_contracts.ttl"
        )
        self._ontology_path = Path(path)
        self._graph = Graph()
        self._load_ontology()

    def _load_ontology(self) -> None:
        """Load and parse the OWL ontology file."""
        if not self._ontology_path.exists():
            raise FileNotFoundError(
                f"Ontology file not found: {self._ontology_path}. "
                "Set ONTOLOGY_PATH to a valid OWL file path."
            )
        fmt = "turtle" if str(self._ontology_path).lower().endswith(".ttl") else "xml"
        self._graph.parse(str(self._ontology_path), format=fmt)
        logger.info(
            "Ontology loaded: %s (%d triples)",
            self._ontology_path,
            len(self._graph),
        )

    def validate_entity(self, entity_type: str) -> tuple[bool, str | None]:
        """
        Check that the entity type is formally defined in the OWL ontology.

        Args:
            entity_type: Entity type string (e.g., Contract, VendorContract).

        Returns:
            Tuple of (is_valid, rejection_reason). rejection_reason is None if valid.
        """
        return validate_entity(self._graph, entity_type)

    def validate_state_transition(
        self, entity_type: str, current_state: str | None, action: str
    ) -> tuple[bool, str | None, list[str]]:
        """
        Check that the state transition is valid per the state machine.

        Args:
            entity_type: OWL entity type.
            current_state: Current lifecycle state (None for new entities).
            action: Action to perform.

        Returns:
            Tuple of (is_valid, rejection_reason, allowed_actions).
        """
        return validate_state_transition(entity_type, current_state, action)

    def validate_authorization(
        self, user_role: str, action: str, entity_value: float | None = None
    ) -> tuple[bool, str | None]:
        """
        Check that the user's role is authorized to perform the action.

        Applies value thresholds for approve/execute. Uses role hierarchy.

        Args:
            user_role: Role of the user.
            action: Action to perform.
            entity_value: Monetary value (for threshold checks).

        Returns:
            Tuple of (is_authorized, rejection_reason). rejection_reason is None if authorized.
        """
        return validate_authorization(user_role, action, entity_value)

    def validate(
        self,
        entity_type: str,
        entity_id: str,
        current_state: str | None,
        action: str,
        user_role: str,
        entity_value: float | None = None,
    ) -> dict[str, Any]:
        """
        Master validation method - runs all three checks with fail-fast behavior.

        Stops at the first failing check. Returns structured result with
        approval/rejection, reason, and allowed actions for UI guidance.

        Args:
            entity_type: OWL entity type (e.g., VendorContract).
            entity_id: Entity identifier (for logging).
            current_state: Current lifecycle state (None for new entities).
            action: Action to perform (e.g., approve, execute).
            user_role: Role of the user performing the action.
            entity_value: Monetary value (for approve/execute thresholds).

        Returns:
            Dict with keys:
                - approved: bool
                - reason: str (rejection reason or "OK")
                - stage: str ("entity" | "state" | "authorization" | "passed")
                - allowed_actions: list[str] (valid actions from current state)
        """
        logger.info(
            "Validation request: entity_type=%s entity_id=%s state=%s action=%s role=%s value=%s",
            entity_type,
            entity_id,
            current_state,
            action,
            user_role,
            entity_value,
        )

        # Stage 1: Entity check
        ok, reason = self.validate_entity(entity_type)
        if not ok:
            logger.info("Validation rejected at entity stage: %s", reason)
            return {
                "approved": False,
                "reason": reason or "Entity type not valid.",
                "stage": "entity",
                "allowed_actions": [],
            }

        # Stage 2: State check
        ok, reason, allowed = self.validate_state_transition(
            entity_type, current_state, action
        )
        if not ok:
            logger.info("Validation rejected at state stage: %s", reason)
            return {
                "approved": False,
                "reason": reason or "State transition not valid.",
                "stage": "state",
                "allowed_actions": allowed,
            }

        # Stage 3: Authorization check
        ok, reason = self.validate_authorization(user_role, action, entity_value)
        if not ok:
            logger.info("Validation rejected at authorization stage: %s", reason)
            return {
                "approved": False,
                "reason": reason or "Authorization denied.",
                "stage": "authorization",
                "allowed_actions": allowed,
            }

        # All passed
        from firewall.state_machine import get_next_state

        next_state = get_next_state(entity_type, current_state, action)
        next_allowed = get_valid_transitions(entity_type, next_state)
        logger.info("Validation passed for entity_id=%s", entity_id)
        return {
            "approved": True,
            "reason": "OK",
            "stage": "passed",
            "allowed_actions": next_allowed,
        }

    def get_allowed_actions(
        self, entity_type: str, current_state: str | None, user_role: str
    ) -> list[str]:
        """
        Return actions the user can perform from the current state.

        Filters by authorization (role + value thresholds are not applied
        here since we don't have entity value). Returns state-valid actions
        that the role hierarchy suggests the user can perform.

        Args:
            entity_type: OWL entity type.
            current_state: Current state (None for new entities).
            user_role: User's role.

        Returns:
            List of action strings.
        """
        allowed = get_valid_transitions(entity_type, current_state)
        # Filter by role: exclude director-only if not director
        expanded = _expand_roles(user_role)
        if "FinanceDirector" not in expanded:
            allowed = [a for a in allowed if a != "void"]
        return sorted(allowed)

    @property
    def triple_count(self) -> int:
        """Number of RDF triples in the loaded ontology."""
        return len(self._graph)

    @property
    def ontology_path(self) -> str:
        """Path to the loaded ontology file."""
        return str(self._ontology_path)


def _expand_roles(role: str) -> list[str]:
    """Expand role to include ancestors."""
    from firewall.role_hierarchy import expand_role_hierarchy

    return expand_role_hierarchy(role)
