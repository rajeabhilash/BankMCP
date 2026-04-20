param location string = resourceGroup().location
param environmentName string
param logAnalyticsWorkspaceName string
param containerRegistryName string
param keyVaultName string
param apimName string
param selfServiceImage string
param forecastImage string

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: logAnalyticsWorkspaceName
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
  }
}

resource managedEnvironment 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: '${environmentName}-env'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logAnalytics.properties.customerId
        sharedKey: logAnalytics.listKeys().primarySharedKey
      }
    }
  }
}

resource registry 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
  name: containerRegistryName
  location: location
  sku: {
    name: 'Standard'
  }
  properties: {
    adminUserEnabled: false
  }
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-02-01' = {
  name: keyVaultName
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    enableRbacAuthorization: true
  }
}

module containerApps './containerApps.bicep' = {
  name: 'mcp-container-apps'
  params: {
    location: location
    managedEnvironmentId: managedEnvironment.id
    registryServer: registry.properties.loginServer
    selfServiceImage: selfServiceImage
    forecastImage: forecastImage
    keyVaultUri: keyVault.properties.vaultUri
  }
}

module apiManagement './apim.bicep' = {
  name: 'mcp-apim'
  params: {
    location: location
    apimName: apimName
    selfServiceFqdn: containerApps.outputs.selfServiceFqdn
    forecastFqdn: containerApps.outputs.forecastFqdn
  }
}
