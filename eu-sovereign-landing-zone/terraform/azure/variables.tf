variable "platform_subscription_id" {
  type = string
}
variable "tenant_root_group_id" {
  type = string
  description = "Tenant root management group name/ID"
}
variable "prefix" {
  type = string
  default = "sov"
}
variable "primary_location" {
  type = string
  default = "germanywestcentral"
}
variable "secondary_location" {
  type = string
  default = "francecentral"
  description = "DR region; must stay in EU"
}
variable "strict_eu_only" {
  type        = bool
  default     = true
  description = "true = EU member states only; false also allows Norway/Switzerland (EEA/adequacy)."
}
variable "hub_cidr" {
  type = string
  default = "10.10.0.0/22"
}
variable "spoke_cidr" {
  type = string
  default = "10.20.0.0/22"
}
variable "admin_object_ids" {
  type        = list(string)
  description = "Entra object IDs (break-glass security group) administering the HSM"
}
variable "enable_managed_hsm" {
  type = bool
  default = false
  description = "FIPS 140-3 L3 single-tenant HSM (~USD 4/hr)"
}
variable "tags" {
  type = map(string)
  default = {
    data_classification = "restricted"
    sovereignty_zone    = "eu"
    owner               = "platform-engineering"
  }
}
locals {
  allowed_locations = var.strict_eu_only ? [
    "westeurope", "northeurope", "germanywestcentral", "germanynorth", "francecentral",
    "francesouth", "swedencentral", "italynorth", "polandcentral", "spaincentral"
  ] : [
    "westeurope", "northeurope", "germanywestcentral", "germanynorth", "francecentral",
    "francesouth", "swedencentral", "italynorth", "polandcentral", "spaincentral",
    "norwayeast", "norwaywest", "switzerlandnorth", "switzerlandwest"
  ]
}
