#!/usr/bin/env python3
"""
How to bring your own ontology.

1. Create a .ttl file with your entity types (owl:Class, rdfs:subClassOf)
2. Extend state_machine.py with transitions for your entity types
3. Extend auth_rules.py and role_hierarchy.py for your roles
4. Point ONTOLOGY_PATH to your file

Run: python examples/04_custom_ontology.py
"""

import os
from pathlib import Path

from firewall.ontology_firewall import OntologyFirewall

# Option 1: Pass path explicitly
ontology_path = Path(__file__).parent.parent / "ontology" / "enterprise_contracts.ttl"
firewall = OntologyFirewall(ontology_path=str(ontology_path))

# Option 2: Use environment variable
# export ONTOLOGY_PATH=/path/to/my_ontology.ttl
# firewall = OntologyFirewall()

# Validate with your ontology
result = firewall.validate(
    entity_type="VendorContract",
    entity_id="CUSTOM-001",
    current_state="Draft",
    action="submit",
    user_role="ProcurementAnalyst",
    entity_value=None,
)
print(f"Custom ontology validation: approved={result['approved']}, reason={result['reason']}")
