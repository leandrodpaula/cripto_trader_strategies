# Service Account for Cripto Trader Application

resource "google_service_account" "cripto_trader_sa" {
  account_id   = "${var.service_name}-sa-${var.environment}"
  display_name = "Cripto Trader Service Account (${var.environment})"
  description  = "Service account for the cripto-trader application in ${var.environment} environment"
}

# accesss Clour Run Invoker
resource "google_project_iam_member" "cripto_trader_sa_cloudrun" {
  project = var.project_id
  role    = "roles/run.invoker"
  member  = "serviceAccount:${google_service_account.cripto_trader_sa.email}"
}

resource "google_project_iam_member" "cripto_trader_sa_logging" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.cripto_trader_sa.email}"
}

resource "google_project_iam_member" "cripto_trader_sa_monitoring" {
  project = var.project_id
  role    = "roles/monitoring.metricWriter"
  member  = "serviceAccount:${google_service_account.cripto_trader_sa.email}"
}

# Acess Service Account for Cloud Run to access the bucket
resource "google_storage_bucket_iam_member" "data_storage_access" {
  bucket = google_storage_bucket.data_storage.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.cripto_trader_sa.email}"
}



resource "google_project_iam_member" "cripto_trader_sa_secretmanager" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.cripto_trader_sa.email}"
}
