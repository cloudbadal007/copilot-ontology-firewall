"""Tests for entity validator - OWL ontology entity type checks."""

import pytest
from rdflib import Graph

from firewall.validators import validate_entity


def test_valid_entity_types_pass(firewall):
    """Valid entity types (Contract, VendorContract, etc.) pass validation."""
    graph = firewall._graph
    for entity_type in ["Contract", "VendorContract", "ServiceAgreement", "NDA"]:
        ok, reason = validate_entity(graph, entity_type)
        assert ok, f"{entity_type} should pass: {reason}"
        assert reason is None


def test_unknown_entity_type_fails_with_descriptive_error(firewall):
    """Unknown entity type fails with descriptive error."""
    ok, reason = validate_entity(firewall._graph, "NonExistentEntity")
    assert not ok
    assert "not defined" in reason
    assert "NonExistentEntity" in reason
    assert "Valid types" in reason or "valid" in reason.lower()


def test_subtype_vendor_contract_passes(firewall):
    """Subtype VendorContract passes (defined as subClassOf Contract)."""
    ok, reason = validate_entity(firewall._graph, "VendorContract")
    assert ok
    assert reason is None


def test_empty_string_entity_type_fails(firewall):
    """Empty string entity type fails."""
    ok, reason = validate_entity(firewall._graph, "")
    assert not ok
    assert "empty" in reason.lower() or "required" in reason.lower()


def test_case_sensitivity(firewall):
    """Entity type matching is case-sensitive."""
    ok, _ = validate_entity(firewall._graph, "contract")  # lowercase
    assert not ok
    ok, _ = validate_entity(firewall._graph, "Contract")  # correct case
    assert ok


def test_entity_from_wrong_domain_fails(ontology_path):
    """Entity from wrong domain (e.g., HR) fails when using contracts ontology."""
    from rdflib import Graph

    g = Graph()
    g.parse(ontology_path, format="turtle")
    # LeaveRequest is in HR ontology, not contracts
    ok, reason = validate_entity(g, "LeaveRequest")
    assert not ok
    assert "LeaveRequest" in reason or "not defined" in reason


def test_newly_defined_entity_in_ontology_passes(firewall):
    """Newly defined entity in ontology passes."""
    # NDA is in our ontology
    ok, reason = validate_entity(firewall._graph, "NDA")
    assert ok
    assert reason is None


def test_deleted_entity_fails():
    """Deleted entity (removed from ontology) fails when using minimal ontology."""
    from pathlib import Path

    from rdflib import Graph

    base = Path(__file__).parent.parent
    minimal_path = base / "ontology" / "test_minimal.ttl"
    g = Graph()
    g.parse(str(minimal_path), format="turtle")
    # VendorContract is not in minimal ontology (only Contract)
    ok, reason = validate_entity(g, "VendorContract")
    assert not ok
    assert "VendorContract" in reason or "not defined" in reason
