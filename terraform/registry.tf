resource "google_artifact_registry_repository" "cripto_trader_repository" {
  location      = var.region
  repository_id = "versions"
  description   = "Docker repository for trader-bot application"
  format        = "DOCKER"

  docker_config {
    immutable_tags = false
  }

  vulnerability_scanning_config {
    enablement_config = "DISABLED"
  }

  cleanup_policies{
    id = "cleanup-old-images"
    action="KEEP"
    most_recent_versions{
      keep_count=2
    }
  }
}
