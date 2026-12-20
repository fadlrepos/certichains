# main.tf: a "staging" namespace and its configuration, described in Terraform

# --- 1. The tools Terraform needs ---
terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"   # the "provider" that knows how to talk to Kubernetes
      version = ">= 2.30"
    }
  }
}

# --- 2. The targeted cluster: the kind cluster from part 1 ---
provider "kubernetes" {
  config_path    = "~/.kube/config"      # the file where kubectl keeps its access details
  config_context = "kind-certichain"     # the context created by kind
}

# --- 3. The adjustable values ---
variable "ecole" {
  description = "Nom de l'école émettrice"
  type        = string
  default     = "YaneCode Academy"
}

variable "url_verification" {
  description = "Adresse publique de la page de vérification"
  type        = string
  default     = "http://localhost:8080/verifier"
}

# --- 4. The resources to create ---
resource "kubernetes_namespace_v1" "staging" {
  metadata {
    name = "staging"
  }
}

resource "kubernetes_config_map_v1" "certichain" {
  metadata {
    name      = "certichain-config"
    namespace = kubernetes_namespace_v1.staging.metadata[0].name   # depends on the namespace above
  }
  data = {
    ECOLE            = var.ecole
    URL_VERIFICATION = var.url_verification
  }
}

# --- 5. What Terraform shows at the end ---
output "namespace" {
  value = kubernetes_namespace_v1.staging.metadata[0].name
}
