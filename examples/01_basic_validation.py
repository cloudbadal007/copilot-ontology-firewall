#!/usr/bin/env python3
"""
Simplest possible example: validate a single action with the Ontology Firewall.

Run: python examples/01_basic_validation.py
"""

from firewall.ontology_firewall import OntologyFirewall

# Initialize with default ontology
firewall = OntologyFirewall()

# Validate: Procurement Manager approving a $400K contract
result = firewall.validate(
    entity_type="VendorContract",
    entity_id="CONTRACT-2026-001",
    current_state="ReviewComplete",
    action="approve",
    user_role="ProcurementManager",
    entity_value=400_000,
)

print(f"Approved: {result['approved']}")
print(f"Reason: {result['reason']}")
print(f"Stage: {result['stage']}")
print(f"Allowed next actions: {result['allowed_actions']}")
