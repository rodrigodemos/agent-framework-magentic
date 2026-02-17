// Azure OpenAI account + model deployments

@description('Name for the Azure OpenAI account')
param openAiName string

@description('Azure region')
param location string = resourceGroup().location

@description('Chat model deployment name')
param chatDeploymentName string = 'gpt-4o'

@description('Chat model name')
param chatModelName string = 'gpt-4o'

@description('Chat model version')
param chatModelVersion string = '2024-11-20'

@description('Chat model capacity (TPM in thousands)')
param chatModelCapacity int = 30

resource openAi 'Microsoft.CognitiveServices/accounts@2024-10-01' = {
  name: openAiName
  location: location
  kind: 'OpenAI'
  sku: {
    name: 'S0'
  }
  properties: {
    customSubDomainName: openAiName
    publicNetworkAccess: 'Enabled'
  }
}

resource chatDeployment 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: openAi
  name: chatDeploymentName
  sku: {
    name: 'Standard'
    capacity: chatModelCapacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: chatModelName
      version: chatModelVersion
    }
  }
}

output openAiId string = openAi.id
output openAiEndpoint string = openAi.properties.endpoint
output chatDeploymentName string = chatDeployment.name
