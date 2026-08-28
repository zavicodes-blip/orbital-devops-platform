variable "resource_group_name" {
  description = "Name of the Azure resource group"
  type        = string
  default     = "orbital-devops-rg"
}

variable "location" {
  description = "Azure region used for the project"
  type        = string
  default     = "West US 2"
}

variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
  sensitive   = true
}
