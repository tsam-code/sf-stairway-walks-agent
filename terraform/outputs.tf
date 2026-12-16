output "service_account_email" {
  description = "Runtime service account email with least-privilege IAM bindings."
  value       = google_service_account.agent_runtime.email
}

output "cloud_run_url" {
  description = "Deployed Cloud Run endpoint URL for SF Stairway Walks Agent."
  value       = google_cloud_run_v2_service.sf_stairway_agent.uri
}

output "booking_secret_id" {
  description = "Secret Manager resource ID for guided tour booking API key."
  value       = google_secret_manager_secret.booking_api_key.id
}
