# Copilot Studio Custom Connector Setup Guide

This guide walks you through connecting the Ontology Firewall to Microsoft Copilot Studio as a Custom Connector.

## Prerequisites

- Microsoft Copilot Studio (or Power Platform) license
- Deployed Ontology Firewall API (see [deployment guide](../deployment/deployment_guide.md))
- API URL (e.g., `https://your-firewall.azurecontainerapps.io`)

---

## Step 1: Deploy the Firewall API

Deploy the firewall to Azure Container Apps or your preferred hosting:

```bash
# See deployment/deployment_guide.md for full instructions
./deployment/azure_container_apps.sh
```

Ensure the API is reachable and returns 200 on `/health`.

![Deploy firewall](placeholder-screenshot-deploy.png)
*Alt: Deploy the firewall API to Azure Container Apps using the deployment script.*

---

## Step 2: Register as Custom Connector in Power Platform

1. Go to [Power Platform Admin Center](https://admin.powerplatform.microsoft.com/) or [Power Apps](https://make.powerapps.com/)
2. Navigate to **Data** → **Connectors** → **New connector** → **Import from OpenAPI**
3. Upload the `connector_schema.json` from this folder
4. Replace the server URL in the schema with your deployed firewall URL before import, or edit it after import

![Import connector](placeholder-screenshot-import.png)
*Alt: Import the connector schema from OpenAPI/Swagger in Power Platform.*

---

## Step 3: Configure Authentication

1. In the connector definition, go to **Security**
2. Choose one of:
   - **API Key**: Add `x-api-key` header. Set `FIREWALL_API_KEY` in your deployment.
   - **No authentication**: For local/dev only. Not recommended for production.
3. For **API Key**:
   - Create: **New** → **API Key**
   - Parameter name: `x-api-key`
   - Parameter label: `API Key`
   - Pass as: **Header**

![Configure auth](placeholder-screenshot-auth.png)
*Alt: Configure API key authentication for the connector.*

---

## Step 4: Add Firewall Validation to a Copilot Topic

1. Open your Copilot in [Copilot Studio](https://copilotstudio.microsoft.com/)
2. Create or edit a topic that performs contract actions (e.g., approve, execute)
3. Add a **Call an action** node before the actual system action
4. Select your **Ontology Firewall** connector
5. Choose the **validate** action
6. Map variables:
   - `entity_type`: From your entity (e.g., "VendorContract")
   - `entity_id`: Contract ID
   - `current_state`: From your workflow state
   - `action`: The action being attempted (e.g., "approve")
   - `user_role`: From user context or token
   - `entity_value`: Contract value (for threshold checks)
7. Add a **Condition** node: if `approved` is false, show `reason` to the user and exit
8. If `approved` is true, proceed to the actual system action

![Topic flow](placeholder-screenshot-topic.png)
*Alt: Add a Call an action node to validate before executing the real action.*

---

## Step 5: Test with the Sample Topic Flow

Use the example in `sample_topic_flow.yaml` as a reference. Key scenarios to test:

| Scenario | Expected Result |
|----------|-----------------|
| ProcurementManager approves $500K contract | Approved |
| ProcurementManager approves $1.8M contract | Rejected (exceeds $500K limit) |
| FinanceDirector approves $1.8M contract | Approved |
| Draft → Approved (skipping InReview) | Rejected (invalid state transition) |
| Unknown entity type | Rejected (entity not in ontology) |

---

## Step 6: Troubleshooting

### Timeout

- **Cause**: Copilot Studio has a default timeout (~30s). Cold start or slow ontology load can exceed it.
- **Fix**: Ensure min replicas ≥ 1 in Azure Container Apps. Pre-load ontology at startup (already done).

### CORS Errors

- **Cause**: Browser blocks requests from Copilot Studio domain.
- **Fix**: Add `https://copilotstudio.microsoft.com` and `https://*.powerapps.com` to `CORS_ORIGINS` env var.

### 401 Unauthorized

- **Cause**: API key missing or incorrect.
- **Fix**: Verify `FIREWALL_API_KEY` matches the key configured in the connector. For API key auth, the connector must send the header.

### 404 Not Found

- **Cause**: Wrong URL or path.
- **Fix**: Use `/validate` (POST) and `/allowed-actions` (GET). Ensure no trailing slash issues.

### Ontology Not Loaded

- **Cause**: `ONTOLOGY_PATH` points to missing file.
- **Fix**: Mount ontology in container (see deployment guide). Check `/health` for `ontology_triples` > 0.
