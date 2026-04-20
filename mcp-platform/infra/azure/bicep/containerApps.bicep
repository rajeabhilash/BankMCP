param location string
param managedEnvironmentId string
param registryServer string
param selfServiceImage string
param forecastImage string
param keyVaultUri string

resource selfService 'Microsoft.App/containerApps@2024-03-01' = {
  name: 'self-service-mcp'
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    managedEnvironmentId: managedEnvironmentId
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
      }
      registries: [
        {
          server: registryServer
          identity: 'system'
        }
      ]
      secrets: [
        {
          name: 'jwt-secret-key'
          keyVaultUrl: '${keyVaultUri}secrets/jwt-secret-key'
          identity: 'system'
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'self-service-mcp'
          image: selfServiceImage
          env: [
            { name: 'ENVIRONMENT'; value: 'prod' }
            { name: 'MCP_SERVER_NAME'; value: 'self-service-mcp' }
            { name: 'MCP_AGENT_ID'; value: 'self-service-agent' }
            { name: 'JWT_SECRET_KEY'; secretRef: 'jwt-secret-key' }
            { name: 'JWT_AUDIENCE'; value: 'mcp-platform' }
            { name: 'JWT_ISSUER'; value: 'https://issuer.example.com' }
            { name: 'USE_REDIS_CACHE'; value: 'false' }
            { name: 'AZURE_KEY_VAULT_URL'; value: keyVaultUri }
          ]
          probes: [
            {
              type: 'Liveness'
              httpGet: { path: '/health/live'; port: 8000 }
            }
            {
              type: 'Readiness'
              httpGet: { path: '/health/ready'; port: 8000 }
            }
          ]
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
        }
      ]
      scale: {
        minReplicas: 2
        maxReplicas: 10
        rules: [
          {
            name: 'http-scale'
            http: {
              metadata: {
                concurrentRequests: '100'
              }
            }
          }
        ]
      }
    }
  }
}

resource forecast 'Microsoft.App/containerApps@2024-03-01' = {
  name: 'forecast-mcp'
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    managedEnvironmentId: managedEnvironmentId
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
      }
      registries: [
        {
          server: registryServer
          identity: 'system'
        }
      ]
      secrets: [
        {
          name: 'jwt-secret-key'
          keyVaultUrl: '${keyVaultUri}secrets/jwt-secret-key'
          identity: 'system'
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'forecast-mcp'
          image: forecastImage
          env: [
            { name: 'ENVIRONMENT'; value: 'prod' }
            { name: 'MCP_SERVER_NAME'; value: 'forecast-mcp' }
            { name: 'MCP_AGENT_ID'; value: 'forecast-agent' }
            { name: 'JWT_SECRET_KEY'; secretRef: 'jwt-secret-key' }
            { name: 'JWT_AUDIENCE'; value: 'mcp-platform' }
            { name: 'JWT_ISSUER'; value: 'https://issuer.example.com' }
            { name: 'USE_REDIS_CACHE'; value: 'false' }
            { name: 'AZURE_KEY_VAULT_URL'; value: keyVaultUri }
          ]
          probes: [
            {
              type: 'Liveness'
              httpGet: { path: '/health/live'; port: 8000 }
            }
            {
              type: 'Readiness'
              httpGet: { path: '/health/ready'; port: 8000 }
            }
          ]
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
        }
      ]
      scale: {
        minReplicas: 2
        maxReplicas: 10
        rules: [
          {
            name: 'http-scale'
            http: {
              metadata: {
                concurrentRequests: '100'
              }
            }
          }
        ]
      }
    }
  }
}

output selfServiceFqdn string = selfService.properties.configuration.ingress.fqdn
output forecastFqdn string = forecast.properties.configuration.ingress.fqdn
