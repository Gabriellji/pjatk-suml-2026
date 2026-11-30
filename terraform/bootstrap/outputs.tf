output "AZURE_CLIENT_ID" {
  description = "GitHub secret AZURE_CLIENT_ID"
  value       = azuread_application.github.client_id
}

output "AZURE_TENANT_ID" {
  description = "GitHub secret AZURE_TENANT_ID"
  value       = data.azurerm_client_config.current.tenant_id
}

output "AZURE_SUBSCRIPTION_ID" {
  description = "GitHub secret AZURE_SUBSCRIPTION_ID"
  value       = data.azurerm_client_config.current.subscription_id
}

output "state_storage_account" {
  description = "Backend storage account for the app's Terraform state"
  value       = azurerm_storage_account.tfstate.name
}
