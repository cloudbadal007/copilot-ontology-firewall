"""
Pytest fixtures and shared setup for Ontology Firewall tests.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.routes import set_firewall
from firewall.ontology_firewall import OntologyFirewall


@pytest.fixture
def ontology_path() -> str:
    """Path to test ontology (contracts domain)."""
    base = Path(__file__).parent.parent
    return str(base / "ontology" / "enterprise_contracts.ttl")


@pytest.fixture
def firewall(ontology_path: str) -> OntologyFirewall:
    """Create OntologyFirewall instance with test ontology."""
    return OntologyFirewall(ontology_path=ontology_path)


@pytest.fixture
def client(firewall: OntologyFirewall) -> TestClient:
    """Create FastAPI TestClient with firewall pre-initialized."""
    set_firewall(firewall)
    return TestClient(app)


@pytest.fixture
def valid_contract_request() -> dict:
    """Sample valid ActionRequest that passes all three checks."""
    return {
        "entity_type": "VendorContract",
        "entity_id": "CONTRACT-2026-001",
        "current_state": "Approved",
        "action": "execute",
        "user_role": "FinanceDirector",
        "entity_value": 100000.0,
    }


@pytest.fixture
def invalid_role_request() -> dict:
    """Request that fails authorization (Analyst cannot approve)."""
    return {
        "entity_type": "VendorContract",
        "entity_id": "CONTRACT-2026-002",
        "current_state": "ReviewComplete",
        "action": "approve",
        "user_role": "ProcurementAnalyst",
        "entity_value": 100000.0,
    }
