output "acr_login_server" {
  description = "Registry address used in docker tag and docker push"
  value       = azurerm_container_registry.acr.login_server
}

output "app_url" {
  description = "Public HTTPS address of the Container App"
  value       = "https://${azurerm_container_app.app.ingress[0].fqdn}"
}

output "environment_mode" {
  description = "Must be WorkloadProfiles; Express cannot pull from the registry with admin credentials"
  value       = azapi_resource.env.output.properties.environmentMode
}

output "resource_group_name" {
  description = "Resource group of the app, read by the CI deploy job"
  value       = azurerm_resource_group.rg.name
}

output "acr_name" {
  description = "Registry name for az acr login"
  value       = azurerm_container_registry.acr.name
}

output "container_app_name" {
  description = "Container App updated by the CI deploy job"
  value       = azurerm_container_app.app.name
}
