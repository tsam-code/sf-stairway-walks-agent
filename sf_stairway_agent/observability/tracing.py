"""OpenTelemetry distributed tracing with Google Cloud Trace export."""

from __future__ import annotations

import contextlib
from typing import Any, Iterator

from sf_stairway_agent.observability.logging_config import get_logger

logger = get_logger(__name__)

_TRACER_NAME = "sf_stairway_walks_agent"


def configure_distributed_tracing(
    *,
    service_name: str = _TRACER_NAME,
    project_id: str | None = None,
    enable_cloud_trace: bool = True,
) -> Any:
    """Initializes an OpenTelemetry TracerProvider exporting to Google Cloud Trace.

    Args:
        service_name: Logical service name attached to OpenTelemetry Resource.
        project_id: GCP project ID for `CloudTraceSpanExporter`.
        enable_cloud_trace: Whether to attach the Cloud Trace exporter.

    Returns:
        An OpenTelemetry Tracer instance (or a no-op tracer when SDK is absent).
    """
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        resource = Resource.create({"service.name": service_name})
        provider = TracerProvider(resource=resource)

        if enable_cloud_trace and project_id:
            try:
                from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

                exporter = CloudTraceSpanExporter(project_id=project_id)
                provider.add_span_processor(BatchSpanProcessor(exporter))
                logger.info(
                    "tracing_configured",
                    exporter="CloudTraceSpanExporter",
                    project_id=project_id,
                )
            except Exception as exc:
                logger.warning(
                    "cloud_trace_exporter_unavailable",
                    error=str(exc),
                    fallback="local_otel_provider",
                )

        trace.set_tracer_provider(provider)
        return trace.get_tracer(service_name)
    except ImportError:
        logger.warning("opentelemetry_sdk_not_installed", fallback="noop_tracer")
        return None


@contextlib.contextmanager
def traced_operation(span_name: str, **attributes: Any) -> Iterator[Any]:
    """Context manager creating a linked OpenTelemetry span around tool or API calls."""
    try:
        from opentelemetry import trace

        tracer = trace.get_tracer(_TRACER_NAME)
        with tracer.start_as_current_span(span_name) as span:
            for key, value in attributes.items():
                if value is not None:
                    span.set_attribute(key, str(value))
            yield span
    except ImportError:
        yield None
