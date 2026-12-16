"""Structured JSON logging with automatic PII scrubbing for AgentOps observability."""

from __future__ import annotations

import datetime
import json
import logging
import os
import sys
from typing import Any

from sf_stairway_agent.observability.pii import redact_pii_payload


class PiiScrubbingJsonFormatter(logging.Formatter):
    """Formats stdlib log records as Cloud-Logging-compatible structured JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "severity": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        structured_fields = getattr(record, "structured_fields", None)
        if isinstance(structured_fields, dict):
            payload.update(structured_fields)

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        scrubbed = redact_pii_payload(payload, use_cloud_dlp=False)
        return json.dumps(scrubbed, default=str, ensure_ascii=False)


class StructuredAgentLogger:
    """Thin wrapper emitting PII-scrubbed structured JSON events.

    Uses `structlog` when installed and falls back to stdlib `logging` with
    `PiiScrubbingJsonFormatter`, ensuring zero `print()` statements in agent paths.
    """

    def __init__(self, name: str) -> None:
        self._name = name
        self._logger = logging.getLogger(name)
        if not self._logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            handler.setFormatter(PiiScrubbingJsonFormatter())
            self._logger.addHandler(handler)
            self._logger.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
            self._logger.propagate = False

        self._structlog_logger: Any = None
        try:
            import structlog

            self._structlog_logger = structlog.get_logger(name)
        except ImportError:
            self._structlog_logger = None

    def _emit(self, level: int, event: str, **fields: Any) -> None:
        scrubbed_fields = redact_pii_payload(fields, use_cloud_dlp=False)
        scrubbed_event = redact_pii_payload(event, use_cloud_dlp=False)
        if self._structlog_logger is not None:
            level_name = logging.getLevelName(level).lower()
            log_fn = getattr(self._structlog_logger, level_name, self._structlog_logger.info)
            log_fn(scrubbed_event, **scrubbed_fields)
            return
        self._logger.log(
            level,
            scrubbed_event,
            extra={"structured_fields": scrubbed_fields},
        )

    def info(self, event: str, **fields: Any) -> None:
        self._emit(logging.INFO, event, **fields)

    def warning(self, event: str, **fields: Any) -> None:
        self._emit(logging.WARNING, event, **fields)

    def error(self, event: str, **fields: Any) -> None:
        self._emit(logging.ERROR, event, **fields)


def configure_structured_logging() -> None:
    """Configures `structlog` JSON rendering and optional Google Cloud Logging."""
    try:
        import structlog

        def _scrub_processor(_logger: Any, _method: str, event_dict: dict[str, Any]) -> dict[str, Any]:
            return redact_pii_payload(event_dict, use_cloud_dlp=False)

        structlog.configure(
            processors=[
                structlog.processors.TimeStamper(fmt="iso", utc=True),
                structlog.processors.add_log_level,
                _scrub_processor,
                structlog.processors.JSONRenderer(),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
            cache_logger_on_first_use=True,
        )
    except ImportError:
        pass

    if os.environ.get("ENABLE_CLOUD_LOGGING", "false").lower() == "true":
        try:
            import google.cloud.logging

            client = google.cloud.logging.Client()
            client.setup_logging()
        except Exception:
            # Continue with stdout structured JSON (automatically ingested by Cloud Run).
            pass


def get_logger(name: str) -> StructuredAgentLogger:
    """Returns a PII-scrubbing structured JSON logger for the given module."""
    return StructuredAgentLogger(name)
