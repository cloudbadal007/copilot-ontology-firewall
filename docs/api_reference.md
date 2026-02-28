# API Reference

## POST /validate

Validate an AI agent action against the ontology, state machine, and authorization rules.

**Request body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| entity_type | string | Yes | OWL entity type (e.g., VendorContract) |
| entity_id | string | Yes | Entity identifier |
| current_state | string \| null | No | Current state. Null for new entities. |
| action | string | Yes | Action to perform (e.g., approve, execute) |
| user_role | string | Yes | User role |
| entity_value | number \| null | No | Monetary value for threshold checks |

**Response (200):**

```json
{
  "approved": true,
  "reason": "OK",
  "stage": "passed",
  "allowed_actions": ["execute", "void", "archive"]
}
```

---

## GET /allowed-actions

Return actions the user can perform from the given state.

**Query parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| entity_type | string | Yes | OWL entity type |
| current_state | string \| null | No | Current state |
| user_role | string | Yes | User role |

**Response (200):**

```json
{
  "entity_type": "VendorContract",
  "current_state": "Draft",
  "user_role": "ProcurementManager",
  "allowed_actions": ["submit", "archive"]
}
```

---

## GET /health

Health check for load balancers.

**Response (200):**

```json
{
  "status": "healthy",
  "ontology_triples": 87,
  "ontology_path": "ontology/enterprise_contracts.ttl"
}
```

---

## GET /metrics

Validation metrics (in-memory; reset on restart).

**Response (200):**

```json
{
  "total_validations": 150,
  "approved_count": 120,
  "rejected_count": 30,
  "rejected_by_stage": {
    "entity": 5,
    "state": 12,
    "authorization": 13
  }
}
```
