# Troubleshooting

## Ontology file not found

**Symptom**: `FileNotFoundError` at startup.

**Fix**: Set `ONTOLOGY_PATH` to an absolute path or ensure the path is correct relative to the working directory. In Docker, mount the ontology as a volume.

---

## Validation returns "entity type not defined"

**Symptom**: Rejection at entity stage with "not defined in the ontology".

**Fix**: Check that the entity type string matches the ontology exactly (case-sensitive). Use the local name (e.g., `VendorContract`), not the full URI.

---

## CORS errors from Copilot Studio

**Symptom**: Browser blocks requests with CORS error.

**Fix**: Add `https://copilotstudio.microsoft.com` and `https://*.powerapps.com` to `CORS_ORIGINS` environment variable.

---

## Cold start timeout

**Symptom**: First request times out (e.g., 30s).

**Fix**: Set min replicas ≥ 1 in Azure Container Apps so the container stays warm. Ontology is loaded at startup.

---

## 422 on POST /validate

**Symptom**: Validation request returns 422 Unprocessable Entity.

**Fix**: Ensure all required fields are present: `entity_type`, `entity_id`, `action`, `user_role`. Check request body matches the schema in `api/models.py`.
