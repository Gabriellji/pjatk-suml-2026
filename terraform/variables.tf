variable "location" {
  description = "The Azure region where resources will be created"
  type        = string
  default     = "germanywestcentral"
}

variable "resource_group_name" {
  description = "The name of the resource group"
  type        = string
  default     = "rg-loanapp-dev-yh01"
}

variable "acr_name" {
  description = "The name of the Azure Container Registry"
  type        = string
  default     = "acrloanappdevyh01"
}

variable "container_app_name" {
  description = "The name of the Container App"
  type        = string
  default     = "ca-loanapp-dev-yh01"
}

variable "container_app_environment_name" {
  description = "The name of the Container App Environment"
  type        = string
  default     = "cae-loanapp-dev-yh01"
}
