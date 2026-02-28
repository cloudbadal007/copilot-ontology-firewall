"""
Copilot Ontology Firewall - Semantic validation layer for Microsoft Copilot Studio.

Prevents AI agents from executing semantically invalid, unauthorized, or
state-violating actions in enterprise systems.
"""

from firewall.ontology_firewall import OntologyFirewall

__all__ = ["OntologyFirewall"]
