#!/usr/bin/env python3
"""
Full contracts use case: walk through the contract lifecycle with validation.

Run: python examples/02_contracts_domain.py
"""

from firewall.ontology_firewall import OntologyFirewall

firewall = OntologyFirewall()

# Simulate contract workflow
workflow = [
    {"state": None, "action": "create", "role": "ProcurementAnalyst", "value": None},
    {"state": "Draft", "action": "submit", "role": "ProcurementAnalyst", "value": None},
    {"state": "InReview", "action": "complete_review", "role": "LegalCounsel", "value": None},
    {"state": "ReviewComplete", "action": "approve", "role": "ProcurementManager", "value": 450_000},
    {"state": "Approved", "action": "execute", "role": "ProcurementManager", "value": 450_000},
]

print("Contract lifecycle validation:")
for i, step in enumerate(workflow):
    result = firewall.validate(
        entity_type="VendorContract",
        entity_id="CONTRACT-2026-002",
        current_state=step["state"],
        action=step["action"],
        user_role=step["role"],
        entity_value=step["value"],
    )
    status = "✓" if result["approved"] else "✗"
    print(f"  {i + 1}. {step['state'] or 'null'} -> {step['action']}: {status} {result['reason']}")
