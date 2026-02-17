// Application Insights — workspace-based, connected to Log Analytics

@description('Name for the Application Insights resource')
param appInsightsName string

@description('Log Analytics workspace ID')
param workspaceId string

@description('Azure region')
param location string = resourceGroup().location

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: workspaceId
  }
}

output connectionString string = appInsights.properties.ConnectionString
output instrumentationKey string = appInsights.properties.InstrumentationKey
output appInsightsId string = appInsights.id
