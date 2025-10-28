resource "google_cloud_run_v2_job" "default" {
  name     = var.service_name
  location = var.region
  project  = var.project_id
  launch_stage = "GA"
  deletion_protection = false

  template {

    template {
      service_account = google_service_account.cripto_trader_sa.email
      vpc_access {
        egress = "ALL_TRAFFIC"
        connector = google_vpc_access_connector.vpc_connector.id
      }

        volumes {
            name = "app-data"
            gcs {
                bucket = google_storage_bucket.data_storage.name
                read_only = false
            }
        }

      

      containers {

        command = ["bash", "/app/scripts/entrypoint.sh"]
       
        image = var.image
        volume_mounts {
            name = "app-data"
            mount_path = "/mnt/app/"
        }

        resources {
          limits = {
            cpu = "4"
            memory = "8Gi"
          }
        }
        env {
          name = "BINANCE_API_KEY"
          value_source {
            secret_key_ref {
              secret  = google_secret_manager_secret.binance_api_key.secret_id
              version = "latest"
            }
          }
        }
        env {
          name = "BINANCE_SECRET_KEY"
          value_source {
            secret_key_ref {
              secret  = google_secret_manager_secret.binance_secret_key.secret_id
              version = "latest"
            }
          }
        }

        env {
          name  = "LOG_PATH"
          value = "/mnt/app/logs/"
        }
        env {
          name  = "DATABASE_PATH"
          value = "/mnt/app/database/"
        }

      }
    }
  }
  
}

resource "google_cloud_scheduler_job" "job-scheduler" {
  name             = "${var.service_name}-scheduler"
  project          = var.project_id
  region           = var.region
  schedule         = "*/10 * * * *" # Executa a cada 10 minutos
  time_zone        = "America/Sao_Paulo"
  attempt_deadline = "320s"

  http_target {
    http_method = "POST"
    uri         = "https://${var.region}-run.googleapis.com/v1/namespaces/${var.project_id}/jobs/${google_cloud_run_v2_job.default.name}:run"

    oauth_token {
      service_account_email = google_service_account.cripto_trader_sa.email
    }
  }

  depends_on = [ google_cloud_run_v2_job.default]
}

