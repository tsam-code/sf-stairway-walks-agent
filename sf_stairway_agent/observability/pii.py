"""Active PII redaction using Google Cloud DLP with deterministic regex fallback."""

from __future__ import annotations

import os
import re
from typing import Any

# Deterministic PII patterns used both locally and as a defense-in-depth layer.
_PII_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    (
        "PHONE",
        re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}(?!\d)"),
    ),
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("CREDIT_CARD", re.compile(r"\b(?:\d[ -]*?){13,16}\b")),
    ("API_KEY", re.compile(r"\b(?:AIza[0-9A-Za-z\-_]{20,}|sk-[A-Za-z0-9]{20,})\b")),
]

_DLP_INFO_TYPES = [
    {"name": "EMAIL_ADDRESS"},
    {"name": "PHONE_NUMBER"},
    {"name": "US_SOCIAL_SECURITY_NUMBER"},
    {"name": "CREDIT_CARD_NUMBER"},
    {"name": "STREET_ADDRESS"},
]


def _regex_redact(text: str) -> str:
    """Applies deterministic regex masking to a string."""
    redacted = text
    for label, pattern in _PII_PATTERNS:
        redacted = pattern.sub(f"[REDACTED_{label}]", redacted)
    return redacted


def redact_pii_text(
    text: str,
    *,
    use_cloud_dlp: bool | None = None,
    project_id: str | None = None,
) -> str:
    """Scrubs PII from text using Cloud DLP `deidentify_content` + regex defense-in-depth.

    Args:
        text: Raw text that may contain user PII (email, phone, payment, etc.).
        use_cloud_dlp: Override whether to invoke Google Cloud DLP API. Defaults
            to the `ENABLE_DLP_REDACTION` environment variable when a GCP project
            ID is configured.
        project_id: Optional GCP project ID for Cloud DLP parent resource.

    Returns:
        Redacted text safe for structured logs and persistent memory stores.
    """
    if not text:
        return text

    resolved_project = project_id or os.environ.get("GOOGLE_CLOUD_PROJECT", "")
    dlp_enabled = (
        use_cloud_dlp
        if use_cloud_dlp is not None
        else os.environ.get("ENABLE_DLP_REDACTION", "true").lower() == "true"
    )

    candidate = text
    if dlp_enabled and resolved_project:
        try:
            from google.cloud import dlp_v2

            client = dlp_v2.DlpServiceClient()
            parent = f"projects/{resolved_project}/locations/global"
            inspect_config = {"info_types": _DLP_INFO_TYPES}
            deidentify_config = {
                "info_type_transformations": {
                    "transformations": [
                        {
                            "primitive_transformation": {
                                "replace_with_info_type_config": {}
                            }
                        }
                    ]
                }
            }
            response = client.deidentify_content(
                request={
                    "parent": parent,
                    "deidentify_config": deidentify_config,
                    "inspect_config": inspect_config,
                    "item": {"value": candidate},
                }
            )
            candidate = response.item.value
        except Exception:
            # Fail safe to deterministic regex scrubbing so PII is never leaked.
            candidate = text

    return _regex_redact(candidate)


def redact_pii_payload(payload: Any, *, use_cloud_dlp: bool | None = None) -> Any:
    """Recursively scrubs PII from dicts, lists, tuples, and strings."""
    if isinstance(payload, str):
        return redact_pii_text(payload, use_cloud_dlp=use_cloud_dlp)
    if isinstance(payload, dict):
        return {
            key: redact_pii_payload(val, use_cloud_dlp=use_cloud_dlp)
            for key, val in payload.items()
        }
    if isinstance(payload, list):
        return [redact_pii_payload(item, use_cloud_dlp=use_cloud_dlp) for item in payload]
    if isinstance(payload, tuple):
        return tuple(redact_pii_payload(item, use_cloud_dlp=use_cloud_dlp) for item in payload)
    return payload
