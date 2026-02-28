# Ontology Design Guide

## Principles

1. **Entity types** = OWL classes with `rdfs:subClassOf` for hierarchy.
2. **States** = Instances of a state class (e.g., `:Draft a :ContractState`).
3. **Roles** = Instances with `inheritsPermissionsOf` for hierarchy.

## Naming Conventions

- Use PascalCase for classes: `VendorContract`, `ContractState`.
- Use camelCase for properties: `inheritsPermissionsOf`, `contractValue`.

## Minimal Contract Entity

```turtle
:MyContract a owl:Class ;
    rdfs:subClassOf :Contract ;
    rdfs:label "My Contract" ;
    rdfs:comment "Description for documentation." .
```

## Adding a Role

```turtle
:MyRole a :Role ;
    rdfs:label "My Role" ;
    :inheritsPermissionsOf :ExistingRole .
```

## Validation

Ensure valid Turtle syntax:

```bash
python -c "
from rdflib import Graph
g = Graph()
g.parse('ontology/enterprise_contracts.ttl', format='turtle')
print(f'Loaded {len(g)} triples')
"
```

## Extending the Firewall

After adding ontology elements:

1. **State machine**: Add transitions in `firewall/state_machine.py` for new entity types.
2. **Auth rules**: Add thresholds and role checks in `firewall/auth_rules.py`.
3. **Role hierarchy**: Update `firewall/role_hierarchy.py` if not using ontology-based resolution.
