"""
API route definitions for the Ontology Firewall.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from fastapi import APIRouter, Depends, Query

from api.models import (
    ActionRequest,
    AllowedActionsResponse,
    HealthResponse,
    MetricsResponse,
    ValidationResponse,
)

if TYPE_CHECKING:
    from firewall.ontology_firewall import OntologyFirewall

router = APIRouter()

# Module-level firewall instance (set by main.py lifespan)
_firewall: OntologyFirewall | None = None


def set_firewall(fw: OntologyFirewall) -> None:
    """Set the firewall instance for route handlers."""
    global _firewall
    _firewall = fw


def get_firewall() -> OntologyFirewall:
    """Dependency to get the firewall instance."""
    if _firewall is None:
        raise RuntimeError("Firewall not initialized")
    return _firewall


# Metrics counters (in-memory; use Redis for production scale)
_metrics = {
    "total": 0,
    "approved": 0,
    "rejected": 0,
    "by_stage": {"entity": 0, "state": 0, "authorization": 0},
}


@router.post(
    "/validate",
    response_model=ValidationResponse,
    summary="Validate an action",
    description="Run the three-stage validation pipeline (entity, state, authorization) on an AI agent action request.",
    tags=["Validation"],
)
def validate_action(
    request: ActionRequest,
    firewall: OntologyFirewall = Depends(get_firewall),
) -> ValidationResponse:
    """Validate that an action is semantically valid and authorized."""
    result = firewall.validate(
        entity_type=request.entity_type,
        entity_id=request.entity_id,
        current_state=request.current_state,
        action=request.action,
        user_role=request.user_role,
        entity_value=request.entity_value,
    )
    _metrics["total"] += 1
    if result["approved"]:
        _metrics["approved"] += 1
    else:
        _metrics["rejected"] += 1
        stage = result.get("stage", "unknown")
        if stage in _metrics["by_stage"]:
            _metrics["by_stage"][stage] += 1
    return ValidationResponse(**result)


@router.get(
    "/allowed-actions",
    response_model=AllowedActionsResponse,
    summary="Get allowed actions",
    description="Return actions the user can perform from the given entity state.",
    tags=["Validation"],
)
def get_allowed_actions(
    entity_type: str = Query(..., description="OWL entity type"),
    current_state: str | None = Query(
        default=None, description="Current state (omit for new entities)"
    ),
    user_role: str = Query(..., description="User role"),
    firewall: OntologyFirewall = Depends(get_firewall),
) -> AllowedActionsResponse:
    """Get list of actions allowed from current state for the given role."""
    actions = firewall.get_allowed_actions(
        entity_type=entity_type,
        current_state=current_state,
        user_role=user_role,
    )
    return AllowedActionsResponse(
        entity_type=entity_type,
        current_state=current_state,
        user_role=user_role,
        allowed_actions=actions,
    )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns ontology status and triple count.",
    tags=["System"],
)
def health_check(
    firewall: OntologyFirewall = Depends(get_firewall),
) -> HealthResponse:
    """Health check endpoint for load balancers and container orchestration."""
    return HealthResponse(
        status="healthy",
        ontology_triples=firewall.triple_count,
        ontology_path=firewall.ontology_path,
    )


@router.get(
    "/metrics",
    response_model=MetricsResponse,
    summary="Validation metrics",
    description="Returns validation counts by outcome and stage.",
    tags=["System"],
)
def get_metrics() -> MetricsResponse:
    """Metrics endpoint for monitoring."""
    return MetricsResponse(
        total_validations=_metrics["total"],
        approved_count=_metrics["approved"],
        rejected_count=_metrics["rejected"],
        rejected_by_stage=dict(_metrics["by_stage"]),
    )
