#!/bin/bash
# Azure Container Apps deployment script for Copilot Ontology Firewall
# Prerequisites: Azure CLI, logged in (az login), Docker

set -e

RESOURCE_GROUP="${RESOURCE_GROUP:-copilot-firewall-rg}"
LOCATION="${LOCATION:-eastus}"
APP_NAME="${APP_NAME:-copilot-ontology-firewall}"
IMAGE_NAME="${IMAGE_NAME:-copilot-ontology-firewall:latest}"
ACR_NAME="${ACR_NAME:-copilotfirewallacr}"

echo "Deploying Copilot Ontology Firewall to Azure Container Apps"
echo "Resource Group: $RESOURCE_GROUP"
echo "Location: $LOCATION"
echo "App Name: $APP_NAME"

# Create resource group
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none

# Create ACR
az acr create --resource-group "$RESOURCE_GROUP" --name "$ACR_NAME" --sku Basic --output none 2>/dev/null || true

# Build and push image (from project root)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

docker build -t "$ACR_NAME.azurecr.io/$IMAGE_NAME" .
az acr login --name "$ACR_NAME"
docker push "$ACR_NAME.azurecr.io/$IMAGE_NAME"

# Deploy with Bicep (or inline)
az containerapp env create \
  --name "${APP_NAME}-env" \
  --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  --output none 2>/dev/null || true

az containerapp create \
  --name "$APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --environment "${APP_NAME}-env" \
  --image "$ACR_NAME.azurecr.io/$IMAGE_NAME" \
  --target-port 8000 \
  --ingress external \
  --min-replicas 1 \
  --max-replicas 10 \
  --env-vars "ONTOLOGY_PATH=/app/ontology/enterprise_contracts.ttl" \
  --output none

echo "Deployment complete. Get URL with:"
echo "  az containerapp show --name $APP_NAME --resource-group $RESOURCE_GROUP --query properties.configuration.ingress.fqdn -o tsv"
