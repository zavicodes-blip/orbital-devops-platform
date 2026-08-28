output "resource_group_name" {
  description = "Name of the Azure resource group"
  value       = azurerm_resource_group.orbital.name
}

output "resource_group_location" {
  description = "Location of the Azure resource group"
  value       = azurerm_resource_group.orbital.location
}