#!/usr/bin/env python3
"""
HR domain example: uses enterprise_hr.ttl ontology.

Note: The default state machine and auth rules are built for the Contracts domain.
For full HR support, extend state_machine.py and auth_rules.py with HR-specific
transitions and roles. This example demonstrates loading a custom ontology.

Run: python examples/03_hr_domain.py
"""

from pathlib import Path

from firewall.ontology_firewall import OntologyFirewall

# Load HR ontology (entity validation only; state/auth need HR extensions)
ontology_path = Path(__file__).parent.parent / "ontology" / "enterprise_hr.ttl"
firewall = OntologyFirewall(ontology_path=str(ontology_path))

# Validate entity types from HR ontology
for entity_type in ["LeaveRequest", "ExpenseReport", "OnboardingRequest"]:
    ok, reason = firewall.validate_entity(entity_type)
    print(f"  {entity_type}: {'✓' if ok else '✗'} {reason or 'OK'}")

print("\nNote: State and auth validation require HR-specific extensions in state_machine.py and auth_rules.py")
