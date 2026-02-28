# Ontology Extension Guide

This folder contains OWL ontologies used by the Copilot Ontology Firewall for semantic validation.

## Default Ontology: `enterprise_contracts.ttl`

The contracts ontology defines:

- **Entity types**: `Contract`, `VendorContract`, `ServiceAgreement`, `NDA`
- **States**: `Draft`, `InReview`, `ReviewComplete`, `Approved`, `Executed`, `Rejected`, `Archived`
- **Roles**: `ProcurementAnalyst`, `ProcurementManager`, `FinanceDirector`, `LegalCounsel`
- **Role hierarchy**: `ProcurementAnalyst` ← `ProcurementManager` ← `FinanceDirector`

## Adding a New Entity Type

1. Add a new OWL class in your `.ttl` file:

```turtle
:MyNewEntity a owl:Class ;
    rdfs:subClassOf :Contract ;
    rdfs:label "My New Entity" ;
    rdfs:comment "Description of what this entity represents." .
```

2. Add state machine transitions in `firewall/state_machine.py` for the new type (or rely on parent type fallback).

3. Add authorization rules in `firewall/auth_rules.py` if the entity has value thresholds.

## Adding a New Role

1. Add the role instance:

```turtle
:MyNewRole a :Role ;
    rdfs:label "My New Role" ;
    :inheritsPermissionsOf :ExistingRole .
```

2. Add role hierarchy in `firewall/role_hierarchy.py` if not using ontology-based resolution.

3. Add auth rules in `firewall/auth_rules.py`.

## Adding a New State

1. Add the state instance in the ontology.
2. Update `firewall/state_machine.py` with valid transitions to/from the new state.

## Using a Custom Ontology

Set `ONTOLOGY_PATH` to your ontology file:

```bash
export ONTOLOGY_PATH=/path/to/my_ontology.ttl
```

Ensure your ontology uses valid Turtle or RDF/XML syntax. The firewall expects:

- Entity types as `owl:Class` (or `rdfs:Class`)
- Subclasses via `rdfs:subClassOf`
- Role hierarchy via `inheritsPermissionsOf` (or equivalent) if you extend the resolver

## Validation

Test your ontology with rdflib:

```python
from rdflib import Graph
g = Graph()
g.parse("ontology/enterprise_contracts.ttl", format="turtle")
print(f"Loaded {len(g)} triples")
```
