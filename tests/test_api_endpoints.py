"""Integration tests for FastAPI endpoints."""

import pytest


def test_post_validate_returns_200_with_correct_structure(client, valid_contract_request):
    """POST /validate returns 200 with correct structure."""
    response = client.post("/validate", json=valid_contract_request)
    assert response.status_code == 200
    data = response.json()
    assert "approved" in data
    assert "reason" in data
    assert "stage" in data
    assert "allowed_actions" in data
    assert isinstance(data["approved"], bool)
    assert isinstance(data["allowed_actions"], list)


def test_post_validate_with_invalid_json_returns_422(client):
    """POST /validate with invalid JSON returns 422."""
    response = client.post(
        "/validate",
        json={"entity_type": "VendorContract"},  # Missing required fields
    )
    assert response.status_code == 422


def test_get_health_returns_healthy_status(client):
    """GET /health returns healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["ontology_triples"] > 0
    assert "ontology_path" in data


def test_get_allowed_actions_returns_list(client):
    """GET /allowed-actions returns list for valid entity+state."""
    response = client.get(
        "/allowed-actions",
        params={
            "entity_type": "VendorContract",
            "current_state": "Draft",
            "user_role": "ProcurementManager",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "allowed_actions" in data
    assert "submit" in data["allowed_actions"] or "archive" in data["allowed_actions"]


def test_rejection_response_includes_plain_english_reason(
    client, invalid_role_request
):
    """Rejection response includes plain-English reason."""
    response = client.post("/validate", json=invalid_role_request)
    assert response.status_code == 200
    data = response.json()
    assert not data["approved"]
    assert len(data["reason"]) > 10
    assert "Procurement" in data["reason"] or "approve" in data["reason"].lower()


def test_approval_response_includes_allowed_actions_list(
    client, valid_contract_request
):
    """Approval response includes allowed_actions list."""
    response = client.post("/validate", json=valid_contract_request)
    assert response.status_code == 200
    data = response.json()
    assert data["approved"]
    assert "allowed_actions" in data
    assert isinstance(data["allowed_actions"], list)
