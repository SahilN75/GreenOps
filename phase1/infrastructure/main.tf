terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.38"
    }
  }
}

provider "kubernetes" {
  config_path = "/home/ubuntu/.kube/config"
}

resource "kubernetes_namespace" "greenops" {
  metadata {
    name = "greenops"
  }
}

resource "kubernetes_deployment" "demo" {
  metadata {
    name      = "terraform-demo"
    namespace = kubernetes_namespace.greenops.metadata[0].name
  }

  spec {
    replicas = 1

    selector {
      match_labels = {
        app = "terraform-demo"
      }
    }

    template {
      metadata {
        labels = {
          app = "terraform-demo"
        }
      }

      spec {
        container {
          name  = "nginx"
          image = "nginx:alpine"

          resources {
            limits = {
              memory = "64Mi"
              cpu    = "200m"
            }
          }
        }
      }
    }
  }
}
