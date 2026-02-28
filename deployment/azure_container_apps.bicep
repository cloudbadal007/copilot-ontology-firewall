// Bicep template for Copilot Ontology Firewall on Azure Container Apps
// Usage: az deployment group create --resource-group <rg> --template-file azure_container_apps.bicep

@description('Resource group for the deployment')
param resourceGroupName string

@description('Azure region')
param location string = resourceGroup().location

@description('Container image for the firewall')
param image string = 'copilotfirewallacr.azurecr.io/copilot-ontology-firewall:latest'

@description('ACR name for admin credentials')
param acrName string = 'copilotfirewallacr'

@description('Environment variables')
param ontologyPath string = '/app/ontology/enterprise_contracts.ttl'
param logLevel string = 'INFO'

var appName = 'copilot-ontology-firewall'
var envName = '${appName}-env'

resource containerAppEnv 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: envName
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
    }
  }
}

resource containerApp 'Microsoft.App/containerApps@2023-05-01' = {
  name: appName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    managedEnvironmentId: containerAppEnv.id
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
        transport: 'http'
        corsPolicy: {
          allowedOrigins: [
            'https://copilotstudio.microsoft.com'
            'https://*.powerapps.com'
            'https://*.powerplatform.microsoft.com'
          ]
          allowCredentials: true
        }
      }
      registries: [
        {
          server: '${acrName}.azurecr.io'
          identity: containerApp.id
        }
      ]
      secrets: []
      activeRevisionsMode: 'Single'
    }
    template: {
      containers: [
        {
          name: 'firewall'
          image: image
          env: [
            { name: 'ONTOLOGY_PATH', value: ontologyPath }
            { name: 'LOG_LEVEL', value: logLevel }
          ]
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          livenessProbe: {
            httpGet: {
              path: '/health'
              port: 8000
            }
            initialDelaySeconds: 10
            periodSeconds: 10
          }
          readinessProbe: {
            httpGet: {
              path: '/health'
              port: 8000
            }
            initialDelaySeconds: 5
            periodSeconds: 5
          }
        }
      ]
      scale: {
        minReplicas: 2
        maxReplicas: 10
        rules: [
          {
            name: 'http-scaling'
            http: {
              metadata: {
                concurrentRequests: '100'
              }
              auth: []
            }
          }
        ]
      }
    }
  }
}

output firewallUrl string = 'https://${containerApp.properties.configuration.ingress.fqdn}'
