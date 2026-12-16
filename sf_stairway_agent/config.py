"""Configuration and strategic model routing for SF Stairway Walks Agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModelRoutingConfig:
    """Config-driven model selection separating fast triage from deep planning.

    - fast_model (gemini-2.5-flash): Routing, stairway catalog lookups, weather
      checks, and lightweight critic verification.
    - planning_model (gemini-2.5-pro): Multi-stairway itinerary synthesis,
      elevation pacing, and personalized route optimization.
    - compaction_model (gemini-2.5-flash): Background conversation summarization
      for context compaction.
    """

    fast_model: str = field(
        default_factory=lambda: os.environ.get("SF_AGENT_FAST_MODEL", "gemini-2.5-flash")
    )
    planning_model: str = field(
        default_factory=lambda: os.environ.get("SF_AGENT_PLANNING_MODEL", "gemini-2.5-pro")
    )
    compaction_model: str = field(
        default_factory=lambda: os.environ.get("SF_AGENT_COMPACTION_MODEL", "gemini-2.5-flash")
    )


@dataclass(frozen=True)
class AppSettings:
    """Runtime settings for persistence, observability, and cloud deployment."""

    app_name: str = "sf_stairway_walks_agent"
    environment: str = field(
        default_factory=lambda: os.environ.get("APP_ENV", "production")
    )
    gcp_project_id: str = field(
        default_factory=lambda: os.environ.get("GOOGLE_CLOUD_PROJECT", "")
    )
    gcp_location: str = field(
        default_factory=lambda: os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    )
    agent_engine_id: str = field(
        default_factory=lambda: os.environ.get("VERTEX_AGENT_ENGINE_ID", "")
    )
    session_db_url: str = field(
        default_factory=lambda: os.environ.get(
            "SESSION_DATABASE_URL",
            "postgresql+asyncpg://agent_user@127.0.0.1:5432/sf_stairway_sessions",
        )
    )
    enable_cloud_trace: bool = field(
        default_factory=lambda: os.environ.get("ENABLE_CLOUD_TRACE", "true").lower() == "true"
    )
    enable_dlp_redaction: bool = field(
        default_factory=lambda: os.environ.get("ENABLE_DLP_REDACTION", "true").lower() == "true"
    )
    compaction_interval: int = field(
        default_factory=lambda: int(os.environ.get("COMPACTION_INTERVAL", "5"))
    )
    compaction_overlap_size: int = field(
        default_factory=lambda: int(os.environ.get("COMPACTION_OVERLAP_SIZE", "2"))
    )
    context_cache_ttl_seconds: int = field(
        default_factory=lambda: int(os.environ.get("CONTEXT_CACHE_TTL_SECONDS", "1800"))
    )
    models: ModelRoutingConfig = field(default_factory=ModelRoutingConfig)


def load_settings() -> AppSettings:
    """Returns immutable application settings populated from environment."""
    return AppSettings()
