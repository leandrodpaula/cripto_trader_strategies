# Secret for Binance API Keys
resource "google_secret_manager_secret" "binance_api_key" {
  secret_id = "${var.project_id}-binance-api-key-${var.environment}"

  labels = {
    environment = var.environment
    service     = "binance"
    managed_by  = "terraform"
  }
    replication {
        user_managed {
        replicas {
            location = var.region
        }
        }
    }
}

resource "google_secret_manager_secret" "binance_secret_key" {
  secret_id = "${var.project_id}-binance-secret-key-${var.environment}"

  labels = {
    environment = var.environment
    service     = "binance"
    managed_by  = "terraform"
  }

  replication {
    user_managed {
      replicas {
        location = var.region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "binance_api_key_version" {
  secret      = google_secret_manager_secret.binance_api_key.id
  secret_data = var.binance_api_key
  depends_on = [google_secret_manager_secret.binance_api_key]
}

resource "google_secret_manager_secret_version" "binance_secret_key_version" {
  secret      = google_secret_manager_secret.binance_secret_key.id
  secret_data = var.binance_secret_key

  depends_on = [google_secret_manager_secret.binance_secret_key]
}