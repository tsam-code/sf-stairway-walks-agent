"""Secure secret management via Google Cloud Secret Manager with env fallback."""

from __future__ import annotations

import os
from functools import lru_cache

from sf_stairway_agent.observability.logging_config import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=32)
def get_secret(
    secret_id: str,
    *,
    project_id: str | None = None,
    version_id: str = "latest",
    env_fallback: str | None = None,
) -> str | None:
    """Retrieves a secret from Google Cloud Secret Manager without hardcoding keys.

    Resolution order:
      1. Google Cloud Secret Manager (`access_secret_version`) when `project_id`
         or `GOOGLE_CLOUD_PROJECT` is configured.
      2. Environment variable specified by `env_fallback` (for local development
         loaded via `.env`, which is gitignored).

    Args:
        secret_id: Secret Manager secret name (e.g., `sf-stairway-maps-api-key`).
        project_id: Optional GCP project ID hosting the secret.
        version_id: Secret version to access (defaults to `latest`).
        env_fallback: Optional environment variable name for local development.

    Returns:
        Secret payload string if found, otherwise None.
    """
    resolved_project = project_id or os.environ.get("GOOGLE_CLOUD_PROJECT", "")
    if resolved_project:
        try:
            from google.cloud import secretmanager

            client = secretmanager.SecretManagerServiceClient()
            name = f"projects/{resolved_project}/secrets/{secret_id}/versions/{version_id}"
            response = client.access_secret_version(request={"name": name})
            logger.info(
                "secret_loaded_from_secret_manager",
                secret_id=secret_id,
                version=version_id,
            )
            return response.payload.data.decode("utf-8").strip()
        except Exception as exc:
            logger.warning(
                "secret_manager_fallback",
                secret_id=secret_id,
                reason=type(exc).__name__,
            )

    if env_fallback:
        return os.environ.get(env_fallback)
    return None
