resource "kubernetes_namespace_v1" "this" {
  metadata {
    name = var.name
    labels = {
      environment  = var.environment
      "managed-by" = "terraform"
    }
  }
}
