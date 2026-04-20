param location string
param apimName string
param selfServiceFqdn string
param forecastFqdn string

var apimPolicy = loadTextContent('../apim/policy.xml')

resource apim 'Microsoft.ApiManagement/service@2023-09-01-preview' = {
  name: apimName
  location: location
  sku: {
    name: 'Consumption'
    capacity: 0
  }
  properties: {
    publisherEmail: 'platform@example.com'
    publisherName: 'MCP Platform'
  }
}

resource api 'Microsoft.ApiManagement/service/apis@2023-09-01-preview' = {
  name: '${apim.name}/mcp-platform-api'
  properties: {
    path: 'mcp'
    displayName: 'MCP Platform API'
    protocols: [
      'https'
    ]
    serviceUrl: 'https://${selfServiceFqdn}'
  }
}

resource apiPolicy 'Microsoft.ApiManagement/service/apis/policies@2023-09-01-preview' = {
  name: '${api.name}/policy'
  properties: {
    format: 'rawxml'
    value: apimPolicy
  }
}
