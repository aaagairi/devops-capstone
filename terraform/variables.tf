variable "kubeconfig_path" {
  description = "Path to the kubeconfig file"
  type        = string
  default     = "~/.kube/config"
}

variable "kube_context" {
  description = "kubectl context of the kind cluster"
  type        = string
  default     = "kind-capstone"
}

variable "namespaces" {
  description = "Namespaces to create"
  type        = list(string)
  default     = ["monitoring", "logging", "argocd"]
}

variable "environment" {
  description = "Environment label"
  type        = string
  default     = "demo"
}
