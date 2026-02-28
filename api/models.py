"""
Pydantic v2 request and response models for the Ontology Firewall API.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ActionRequest(BaseModel):
    """Request body for /validate endpoint."""

    entity_type: str = Field(
        ...,
        description="OWL entity type (e.g., VendorContract, ServiceAgreement)",
        examples=["VendorContract"],
    )
    entity_id: str = Field(
        ...,
        description="Unique identifier for the entity",
        examples=["CONTRACT-2026-001"],
    )
    current_state: str | None = Field(
        default=None,
        description="Current lifecycle state. None for newly created entities.",
        examples=["Approved", None],
    )
    action: str = Field(
        ...,
        description="Action to perform (e.g., approve, execute, submit)",
        examples=["approve"],
    )
    user_role: str = Field(
        ...,
        description="Role of the user performing the action",
        examples=["ProcurementManager"],
    )
    entity_value: float | None = Field(
        default=None,
        description="Monetary value of the entity (for threshold checks)",
        examples=[450000.0],
    )


class ValidationResponse(BaseModel):
    """Response from /validate endpoint."""

    approved: bool = Field(..., description="Whether the action was approved")
    reason: str = Field(..., description="Approval confirmation or rejection reason")
    stage: str = Field(
        ...,
        description="Stage at which validation ended: entity, state, authorization, or passed",
    )
    allowed_actions: list[str] = Field(
        default_factory=list,
        description="Valid actions from current (or next) state",
    )


class AllowedActionsResponse(BaseModel):
    """Response from /allowed-actions endpoint."""

    entity_type: str = Field(..., description="Entity type queried")
    current_state: str | None = Field(..., description="Current state")
    user_role: str = Field(..., description="User role")
    allowed_actions: list[str] = Field(
        ...,
        description="Actions the user can perform from this state",
    )


class HealthResponse(BaseModel):
    """Response from /health endpoint."""

    status: str = Field(..., description="healthy or unhealthy")
    ontology_triples: int = Field(..., description="Number of RDF triples loaded")
    ontology_path: str = Field(..., description="Path to ontology file")


class MetricsResponse(BaseModel):
    """Response from /metrics endpoint."""

    total_validations: int = Field(..., description="Total validation requests")
    approved_count: int = Field(..., description="Number of approved validations")
    rejected_count: int = Field(..., description="Number of rejected validations")
    rejected_by_stage: dict[str, int] = Field(
        default_factory=dict,
        description="Rejection count by stage (entity, state, authorization)",
    )
