"""Vertex AI Agent Engine deployment wrapper with Cloud Trace enabled."""

from __future__ import annotations

from vertexai.preview.reasoning_engines import AdkApp

from sf_stairway_agent.agent import root_agent
from sf_stairway_agent.config import load_settings
from sf_stairway_agent.observability.logging_config import get_logger

logger = get_logger(__name__)


def build_agent_engine_app() -> AdkApp:
    """Wraps `root_agent` in Vertex AI `AdkApp` with managed Cloud Trace telemetry."""
    settings = load_settings()
    logger.info(
        "building_vertex_adk_app",
        app_name=settings.app_name,
        location=settings.gcp_location,
        enable_tracing=settings.enable_cloud_trace,
    )
    return AdkApp(
        agent=root_agent,
        enable_tracing=settings.enable_cloud_trace,
    )


adk_engine_app = build_agent_engine_app()
