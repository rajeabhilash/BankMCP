param location string
param apimName string
param selfServiceFqdn string
param forecastFqdn string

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
