resource "google_compute_network" "vpc_network" {
  name                    = "${var.service_name}-vpc-${var.environment}"
  auto_create_subnetworks = false

}

resource "google_compute_subnetwork" "subnet" {
  name          = "${var.service_name}-subnet-${var.environment}"
  ip_cidr_range = "10.10.0.0/28"
  region        = var.region
  network       = google_compute_network.vpc_network.id 
    private_ip_google_access = true
}


resource "google_vpc_access_connector" "vpc_connector" {
  name   = "ct-vpc-conn"
  region = var.region
  subnet {
    name          = google_compute_subnetwork.subnet.name
  }
  machine_type = "e2-micro"
  min_instances = 2
  max_instances = 3
depends_on = [google_compute_subnetwork.subnet]
}

resource "google_compute_router" "router" {
  name    = "${var.service_name}-router-${var.environment}"
  region  = google_compute_subnetwork.subnet.region
  network = google_compute_network.vpc_network.id

}

resource "google_compute_router_nat" "nat" {
  name                               = "${var.service_name}-nat-${var.environment}"
  router                             = google_compute_router.router.name
  region                             = google_compute_router.router.region
  source_subnetwork_ip_ranges_to_nat = "LIST_OF_SUBNETWORKS"
  nat_ip_allocate_option             = "AUTO_ONLY"

  subnetwork {
    name                    = google_compute_subnetwork.subnet.id
    source_ip_ranges_to_nat = ["ALL_IP_RANGES"]
  }
}

resource "google_compute_firewall" "allow_egress" {
  name    = "${var.service_name}-allow-egress-${var.environment}"
  network = google_compute_network.vpc_network.name
  direction = "EGRESS"
  allow {
    protocol = "all"
  }
  destination_ranges = ["0.0.0.0/0"]
  source_ranges      = [google_compute_subnetwork.subnet.ip_cidr_range]
}