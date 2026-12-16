variable "project_id" {
  description = "Google Cloud project ID for deploying SF Stairway Walks Agent."
  type        = string
}

variable "region" {
  description = "Google Cloud region for Cloud Run, Artifact Registry, and Vertex AI."
  type        = string
  default     = "us-central1"
}

variable "service_name" {
  description = "Base name for Cloud Run service, Artifact Registry, and service account."
  type        = string
  default     = "sf-stairway-walks-agent"
}

variable "image_tag" {
  description = "Container image tag deployed to Cloud Run."
  type        = string
  default     = "latest"
}
