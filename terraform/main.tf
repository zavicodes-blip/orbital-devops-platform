resource "azurerm_resource_group" "orbital" {
  name     = var.resource_group_name
  location = var.location

  tags = {
    project     = "orbital-devops-platform"
    environment = "dev"
  }
}