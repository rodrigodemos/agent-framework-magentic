// Log Analytics workspace — shared by Container App diagnostics and Application Insights

@description('Base name for the Log Analytics workspace')
param workspaceName string

@description('Azure region')
param location string = resourceGroup().location

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: workspaceName
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
  }
}

output workspaceId string = logAnalytics.id
output workspaceName string = logAnalytics.name
output customerId string = logAnalytics.properties.customerId
output primarySharedKey string = listKeys(logAnalytics.id, '2023-09-01').primarySharedKey
