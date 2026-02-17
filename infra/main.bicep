// Main Bicep template — orchestrates all infrastructure modules
// Deploys: Log Analytics, App Insights, Azure OpenAI, ACR, Managed Identity, Container App

targetScope = 'resourceGroup'

@description('Base name used to derive resource names')
param baseName string = 'magentic'

@description('Azure region for all resources')
param location string = resourceGroup().location

@description('Container image to deploy (e.g., myacr.azurecr.io/magentic-agent:latest)')
param containerImage string = 'mcr.microsoft.com/azuredocs/containerapps-helloworld:latest'

@description('Chat model deployment name')
param chatDeploymentName string = 'gpt-4o'

@description('Chat model capacity (TPM in thousands)')
param chatModelCapacity int = 30

// ─── Log Analytics ───
module logAnalytics 'modules/log-analytics.bicep' = {
  name: 'log-analytics'
  params: {
    workspaceName: '${baseName}-logs'
    location: location
  }
}

// ─── Application Insights ───
module appInsights 'modules/app-insights.bicep' = {
  name: 'app-insights'
  params: {
    appInsightsName: '${baseName}-appinsights'
    workspaceId: logAnalytics.outputs.workspaceId
    location: location
  }
}

// ─── Azure OpenAI ───
module openAi 'modules/openai.bicep' = {
  name: 'openai'
  params: {
    openAiName: '${baseName}-openai'
    location: location
    chatDeploymentName: chatDeploymentName
    chatModelCapacity: chatModelCapacity
  }
}

// ─── Azure Container Registry ───
module acr 'modules/acr.bicep' = {
  name: 'acr'
  params: {
    acrName: replace('${baseName}acr', '-', '')
    location: location
  }
}

// ─── Managed Identity + Role Assignments ───
module identity 'modules/identity.bicep' = {
  name: 'identity'
  params: {
    identityName: '${baseName}-identity'
    location: location
    openAiAccountId: openAi.outputs.openAiId
    acrId: acr.outputs.acrId
  }
}

// ─── Container App ───
module containerApp 'modules/container-app.bicep' = {
  name: 'container-app'
  params: {
    containerAppName: '${baseName}-app'
    environmentName: '${baseName}-env'
    location: location
    logAnalyticsCustomerId: logAnalytics.outputs.customerId
    logAnalyticsPrimaryKey: logAnalytics.outputs.primarySharedKey
    identityId: identity.outputs.identityId
    identityClientId: identity.outputs.identityClientId
    containerImage: containerImage
    acrLoginServer: acr.outputs.acrLoginServer
    azureOpenAiEndpoint: openAi.outputs.openAiEndpoint
    azureOpenAiChatDeployment: openAi.outputs.chatDeploymentName
    appInsightsConnectionString: appInsights.outputs.connectionString
  }
}

// ─── Outputs ───
output containerAppFqdn string = containerApp.outputs.containerAppFqdn
output acrLoginServer string = acr.outputs.acrLoginServer
output openAiEndpoint string = openAi.outputs.openAiEndpoint
output appInsightsConnectionString string = appInsights.outputs.connectionString
