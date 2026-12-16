"""Persistent session state and async off-path memory consolidation for ADK."""

from __future__ import annotations

import asyncio
from typing import Any

from sf_stairway_agent.config import AppSettings
from sf_stairway_agent.observability.logging_config import get_logger
from sf_stairway_agent.observability.pii import redact_pii_text

logger = get_logger(__name__)

# Track background tasks so graceful shutdown or tests can inspect pending tasks.
_BACKGROUND_MEMORY_TASKS: set[asyncio.Task[Any]] = set()


def build_persistent_session_service(settings: AppSettings) -> Any:
    """Creates a persistent ADK session service (Vertex AI or Cloud SQL/Postgres).

    Uses `VertexAiSessionService` when deployed on Vertex AI Agent Engine
    (`agent_engine_id` + `gcp_project_id`), otherwise falls back to
    `DatabaseSessionService` backed by `SESSION_DATABASE_URL` (Cloud SQL / Postgres).
    """
    if settings.agent_engine_id and settings.gcp_project_id:
        from google.adk.sessions import VertexAiSessionService

        logger.info(
            "session_service_initialized",
            backend="VertexAiSessionService",
            project_id=settings.gcp_project_id,
            location=settings.gcp_location,
        )
        return VertexAiSessionService(
            project=settings.gcp_project_id,
            location=settings.gcp_location,
            agent_engine_id=settings.agent_engine_id,
        )

    from google.adk.sessions import DatabaseSessionService

    logger.info(
        "session_service_initialized",
        backend="DatabaseSessionService",
    )
    return DatabaseSessionService(db_url=settings.session_db_url)


def build_persistent_memory_service(settings: AppSettings) -> Any | None:
    """Creates `VertexAiMemoryBankService` for durable cross-session tourist preferences."""
    if settings.agent_engine_id and settings.gcp_project_id:
        from google.adk.memory import VertexAiMemoryBankService

        logger.info(
            "memory_service_initialized",
            backend="VertexAiMemoryBankService",
            project_id=settings.gcp_project_id,
            location=settings.gcp_location,
        )
        return VertexAiMemoryBankService(
            project=settings.gcp_project_id,
            location=settings.gcp_location,
            agent_engine_id=settings.agent_engine_id,
        )

    logger.info(
        "memory_service_deferred",
        reason="VERTEX_AGENT_ENGINE_ID_not_configured",
    )
    return None


def _scrub_session_events_for_memory(session: Any) -> Any:
    """Redacts PII from session event text parts before persisting to Memory Bank."""
    for event in getattr(session, "events", None) or []:
        content = getattr(event, "content", None)
        for part in getattr(content, "parts", None) or []:
            text = getattr(part, "text", None)
            if isinstance(text, str) and text:
                part.text = redact_pii_text(text)
    return session


async def _consolidate_session_memory_async(memory_service: Any, session: Any) -> None:
    """Runs PII scrubbing and Memory Bank consolidation off the user request path."""
    session_id = getattr(session, "id", "unknown")
    try:
        scrubbed_session = _scrub_session_events_for_memory(session)
        await memory_service.add_session_to_memory(scrubbed_session)
        logger.info(
            "async_memory_consolidation_succeeded",
            session_id=session_id,
        )
    except Exception as exc:
        logger.error(
            "async_memory_consolidation_failed",
            session_id=session_id,
            error_type=type(exc).__name__,
        )


def schedule_async_memory_consolidation(callback_context: Any) -> None:
    """ADK `after_agent_callback` scheduling off-path memory consolidation.

    Uses `asyncio.create_task(...)` so expensive memory extraction and
    consolidation never block the tourist's response turn.
    """
    invocation_ctx = getattr(callback_context, "_invocation_context", None)
    memory_service = getattr(invocation_ctx, "memory_service", None)
    session = getattr(invocation_ctx, "session", None)

    if memory_service is None or session is None:
        return None

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        logger.warning("async_memory_skipped_no_running_event_loop")
        return None

    task = asyncio.create_task(_consolidate_session_memory_async(memory_service, session))
    _BACKGROUND_MEMORY_TASKS.add(task)
    task.add_done_callback(_BACKGROUND_MEMORY_TASKS.discard)
    logger.info(
        "async_memory_consolidation_scheduled",
        session_id=getattr(session, "id", "unknown"),
    )
    return None
