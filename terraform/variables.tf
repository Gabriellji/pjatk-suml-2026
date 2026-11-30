variable "location" {
  description = "The Azure region where resources will be created"
  type        = string
  default     = "francecentral"
}

variable "resource_group_name" {
  description = "The name of the resource group"
  type        = string
  default     = "rg-creditapp-dev-frc"
}

variable "acr_name" {
  description = "The name of the Azure Container Registry"
  type        = string
  default     = "acrcreditappdevyh01"
}

variable "container_app_name" {
  description = "The name of the Container App"
  type        = string
  default     = "ca-creditapp-dev-frc"
}

variable "container_app_environment_name" {
  description = "The name of the Container App Environment"
  type        = string
  default     = "cae-creditapp-dev-frc"
}

variable "container_image" {
  description = "Image used when the Container App is first created; later deploys change it with az containerapp update"
  type        = string
  default     = "mcr.microsoft.com/azuredocs/containerapps-helloworld:latest"
}

variable "min_replicas" {
  description = "0 = scale to zero while nobody looks; 1 = no cold start (before a demo or grading)"
  type        = number
  default     = 0
}
