terraform {
  required_version = ">= 1.5.0"

  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.30"
    }
  }
}

provider "kubernetes" {
  config_path    = var.kubeconfig_path
  config_context = var.kube_context
}

module "namespaces" {
  source      = "./modules/namespace"
  for_each    = toset(var.namespaces)
  name        = each.value
  environment = var.environment
}
