terraform {
  required_version = ">= 1.11.0"

  backend "azurerm" {
    resource_group_name  = "rg-creditapp-tfstate-frc"
    storage_account_name = "stcreditapptfyh01"
    container_name       = "tfstate"
    key                  = "creditapp.tfstate"
    use_azuread_auth     = true
  }

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.0"
    }
  }
}

provider "azurerm" {
  features {}
}

provider "azapi" {}
