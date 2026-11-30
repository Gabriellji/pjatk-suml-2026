variable "location" {
  description = "Azure region for the Terraform state storage"
  type        = string
  default     = "francecentral"
}

variable "state_resource_group_name" {
  description = "Resource group that holds only the Terraform state; never destroyed with the app"
  type        = string
  default     = "rg-creditapp-tfstate-frc"
}

variable "state_storage_account_name" {
  description = "Storage account for the Terraform state (globally unique, lowercase letters and digits)"
  type        = string
  default     = "stcreditapptfyh01"
}

variable "github_identity_name" {
  description = "Display name of the Entra ID application that GitHub Actions signs in as"
  type        = string
  default     = "sp-suml-github-yh02"
}

variable "github_repository" {
  description = "GitHub repository allowed to sign in, as owner/name"
  type        = string
  default     = "Gabriellji/pjatk-suml-2026"
}

variable "github_oidc_repository" {
  description = "Repository part of the GitHub OIDC subject; GitHub now sends owner@ownerId/name@repoId"
  type        = string
  default     = "Gabriellji@55960149/pjatk-suml-2026@1464467314"
}
