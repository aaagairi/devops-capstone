output "namespace_names" {
  description = "Namespaces created by Terraform"
  value       = [for m in module.namespaces : m.name]
}

output "cluster_context" {
  description = "Cluster Terraform deployed to"
  value       = var.kube_context
}
