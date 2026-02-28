# Architecture Deep Dive

## 1. System Overview

The Copilot Ontology Firewall consists of three main components:

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  OWL Ontology   │────▶│  Ontology        │────▶│  FastAPI REST       │
│  (Turtle/RDF)   │     │  Firewall        │     │  Service            │
│                 │     │  (3 validators)  │     │  /validate, /health  │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
        │                          │                        │
        │                          │                        │
        ▼                          ▼                        ▼
  Entity types,             Entity check,            Copilot Studio
  states, roles             State check,              Custom Connector
                           Auth check
```

- **Ontology**: Formal OWL definitions of entity types, states, and roles. Single source of truth.
- **Firewall**: Python module that loads the ontology and runs three validation stages.
- **API**: REST layer for Copilot Studio integration. Exposes `/validate` and `/allowed-actions`.

---

## 2. The Three-Stage Validation Pipeline

```
Request (entity_type, action, user_role, ...)
        │
        ▼
┌───────────────────┐
│ 1. Entity Check   │  Is entity_type in ontology?
└─────────┬─────────┘
          │ Pass
          ▼
┌───────────────────┐
│ 2. State Check    │  Is (current_state, action) valid?
└─────────┬─────────┘
          │ Pass
          ▼
┌───────────────────┐
│ 3. Auth Check     │  Can user_role perform action at entity_value?
└─────────┬─────────┘
          │ Pass
          ▼
    APPROVED
```

**Fail-fast**: If any stage fails, the pipeline stops and returns a plain-English rejection reason. No further checks run.

---

## 3. OWL Ontology Design Decisions

**Why OWL over JSON Schema or Pydantic?**

| Approach | Pros | Cons |
|----------|------|------|
| **OWL** | Formal semantics, subclass reasoning, tooling (Protege), standards-based | Steeper learning curve |
| **JSON Schema** | Simple, widely used | No inheritance, no formal semantics |
| **Pydantic** | Python-native, fast | Tightly coupled to code, no cross-language reuse |

We chose OWL because:
1. **Semantic validation**: Entity types have formal meaning. "VendorContract" is a subclass of "Contract" — reasoning applies.
2. **Enterprise alignment**: Ontologies are used in knowledge graphs, data catalogs (Purview), and compliance.
3. **Extensibility**: New entity types can be added without code changes if the state machine supports fallback.

---

## 4. State Machine Design

Business processes map to state transitions:

```
                    create
    null ──────────────────────▶ Draft
                                    │
                                    │ submit
                                    ▼
                                InReview
                                    │
                    complete_review │ reject
                                    ▼
                            ReviewComplete
                                    │
                    approve         │ reject
                                    ▼
                                Approved
                                    │
                    execute         │ void
                                    ▼
                                Executed (terminal)
```

Terminal states: `Executed`, `Rejected`, `Archived` — no further actions.

---

## 5. Role Hierarchy Resolution

```
FinanceDirector
    └── inherits ProcurementManager
            └── inherits ProcurementAnalyst

LegalCounsel (parallel, no inheritance)
```

Algorithm:
1. Expand user role to include all ancestors.
2. For each action, check if any role in the expanded set is authorized.
3. Apply value thresholds (e.g., Manager ≤ $500K for approve).

---

## 6. Performance Characteristics

- **Latency**: ~47ms per validation (warm, in-memory ontology).
- **Memory**: Ontology parsed once at startup, cached. Typical contracts ontology: <1MB.
- **Scaling**: Stateless. Horizontal scaling via replicas. Consider Redis for metrics at high throughput.

---

## 7. Failure Modes

| Failure | Behavior |
|---------|----------|
| Ontology file missing | Startup fails. API does not start. |
| Malformed ontology | rdflib parse error at startup. |
| Invalid entity type | Rejected at stage 1 with descriptive message. |
| Invalid state transition | Rejected at stage 2 with allowed actions list. |
| Unauthorized role | Rejected at stage 3 with plain-English reason. |

---

## 8. Integration Patterns

- **Pre-action gate**: Copilot calls `/validate` before executing any system action.
- **Proactive guidance**: `/allowed-actions` returns valid next steps for the agent to suggest.
- **Audit**: Log all validation requests (approved and rejected) for compliance.

---

## 9. Comparison with Alternatives

| Alternative | Limitation |
|-------------|------------|
| **Pydantic validation** | No semantic reasoning. Entity types are strings. |
| **Database constraints** | Enforced at write time. AI may never reach the DB. |
| **Salesforce pre-built ontology** | Vendor lock-in. Not portable to Copilot or other agents. |

See the [Medium article series](https://medium.com/@cloudpankaj/the-ontology-firewall-why-enterprise-ai-agents-are-failing-in-production-and-the-architecture-7d4a13bbfaaf) for the full narrative.

---

## 10. Future Architecture

- **MCP-native version**: Expose firewall as Model Context Protocol tool for agent tool-calling.
- **Multi-ontology support**: Load multiple ontologies (contracts + HR) with domain routing.
- **SPARQL queries**: Complex constraints (e.g., "no contract with same vendor in parallel") via SPARQL.
