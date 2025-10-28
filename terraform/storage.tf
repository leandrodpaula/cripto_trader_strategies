# Cloud Storage buckets for cripto-trader application

# Main data storage bucket
resource "google_storage_bucket" "data_storage" {
  name          = "${var.service_name}-data-${var.environment}"
  location      = var.region
  force_destroy = true

  versioning {
    enabled = false
  }

  uniform_bucket_level_access = true

  labels = {
    environment = var.environment
    service     = var.service_name
    purpose     = "data-storage"
  }
}

