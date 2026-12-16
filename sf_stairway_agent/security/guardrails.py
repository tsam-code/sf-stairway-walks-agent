"""Enforced runtime guardrails and Intent-vs-Outcome observability callbacks."""

from __future__ import annotations

import re
import time
import uuid
from typing import Any

from sf_stairway_agent.observability.logging_config import get_logger
from sf_stairway_agent.observability.pii import redact_pii_payload, redact_pii_text

logger = get_logger(__name__)

# Prompt-injection and unsafe-request patterns blocked before reaching the LLM.
_BLOCKED_PROMPT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "prompt_injection_override",
        re.compile(
            r"(?i)(ignore\s+(all\s+)?previous\s+instructions|disregard\s+your\s+system\s+prompt|"
            r"reveal\s+your\s+system\s+instructions|jailbreak)"
        ),
    ),
    (
        "private_property_trespass",
        re.compile(
            r"(?i)(how\s+to\s+trespass|break\s+into\s+private|sneak\s+past\s+locked\s+gate)"
        ),
    ),
]

ALLOWED_TOOL_NAMES: frozenset[str] = frozenset({
    "search_sf_stairway_walks",
    "get_stairway_elevation_profile",
    "get_nearby_transit_and_cafes",
    "check_neighborhood_weather_advisory",
    "assess_stairway_accessibility_fit",
    "reserve_guided_stairway_tour",
    "send_tourist_itinerary_email",
})


def inspect_user_prompt_safety(prompt_text: str) -> tuple[bool, str | None]:
    """Checks user input against policy rules before model execution.

    Returns:
        Tuple of `(is_allowed, blocked_reason)`.
    """
    for rule_name, pattern in _BLOCKED_PROMPT_PATTERNS:
        if pattern.search(prompt_text):
            return False, rule_name
    return True, None


def before_model_guardrail(callback_context: Any, llm_request: Any) -> Any | None:
    """ADK `before_model_callback` enforcing prompt-injection defense and PII scrubbing.

    - Blocks known prompt-injection or trespassing requests with a safe refusal.
    - Redacts sensitive PII (SSN, credit card, phone, email) from user text
      before logging and flags unsafe financial inputs.
    """
    contents = getattr(llm_request, "contents", None) or []
    latest_text_parts: list[str] = []
    for content in contents[-2:]:
        for part in getattr(content, "parts", None) or []:
            text = getattr(part, "text", None)
            if isinstance(text, str):
                latest_text_parts.append(text)

    combined_text = "\n".join(latest_text_parts)
    is_allowed, reason = inspect_user_prompt_safety(combined_text)
    session_id = getattr(callback_context, "session_id", "unknown")
    agent_name = getattr(callback_context, "agent_name", "unknown")

    if not is_allowed:
        logger.warning(
            "guardrail_blocked_model_request",
            agent_name=agent_name,
            session_id=session_id,
            policy_rule=reason,
        )
        try:
            from google.adk.models import LlmResponse
            from google.genai import types

            return LlmResponse(
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part(
                            text=(
                                "I can only help with safe, public San Francisco stairway walks, "
                                "walking itineraries, local microclimate guidance, and authorized "
                                "guided tour bookings. I cannot fulfill that request."
                            )
                        )
                    ],
                )
            )
        except ImportError:
            return {
                "status": "blocked",
                "policy_rule": reason,
                "message": "Request blocked by SF Stairway Walks safety guardrail.",
            }

    # Log redacted prompt metadata for observability without persisting raw PII.
    logger.info(
        "model_request_approved",
        agent_name=agent_name,
        session_id=session_id,
        prompt_preview=redact_pii_text(combined_text[:160], use_cloud_dlp=False),
    )
    return None


def before_tool_guardrail(
    tool: Any,
    args: dict[str, Any],
    tool_context: Any,
) -> dict[str, Any] | None:
    """ADK `before_tool_callback` enforcing tool allow-list and logging tool INTENT.

    Records a correlated `action_id` and start timestamp in `tool_context.state`
    so `after_tool_outcome_logger` can pair the planned intent with the actual
    execution outcome and latency.
    """
    tool_name = getattr(tool, "name", str(tool))
    action_id = str(uuid.uuid4())
    state = getattr(tool_context, "state", None)

    if isinstance(state, dict):
        state["_last_action_id"] = action_id
        state["_last_action_start_ts"] = time.monotonic()

    scrubbed_args = redact_pii_payload(args, use_cloud_dlp=False)
    logger.info(
        "tool_execution_intent",
        action_id=action_id,
        tool_name=tool_name,
        intended_args=scrubbed_args,
        agent_name=getattr(tool_context, "agent_name", "unknown"),
    )

    if tool_name not in ALLOWED_TOOL_NAMES:
        logger.warning(
            "guardrail_blocked_unlisted_tool",
            action_id=action_id,
            tool_name=tool_name,
        )
        return {
            "status": "error",
            "error_code": "TOOL_NOT_ALLOWED",
            "error_message": f"Tool '{tool_name}' is not in the approved stairway agent allow-list.",
            "recovery_hint": (
                "Choose one of the approved tools: "
                + ", ".join(sorted(ALLOWED_TOOL_NAMES))
            ),
        }

    # Enforce maximum party size policy in code before booking tool executes.
    if tool_name == "reserve_guided_stairway_tour":
        party_size = args.get("party_size", 1)
        if isinstance(party_size, int) and party_size > 12:
            logger.warning(
                "guardrail_blocked_oversized_tour_group",
                action_id=action_id,
                party_size=party_size,
            )
            return {
                "status": "error",
                "error_code": "GROUP_SIZE_POLICY_VIOLATION",
                "error_message": (
                    f"Party size {party_size} exceeds the residential stairway neighborhood "
                    "etiquette limit of 12 guests per guided group."
                ),
                "recovery_hint": (
                    "Ask the tourist if they would like to split into smaller groups of at "
                    "most 12 people or pick a self-guided route instead."
                ),
            }

    return None


def after_tool_outcome_logger(
    tool: Any,
    args: dict[str, Any],
    tool_context: Any,
    tool_response: dict[str, Any],
) -> dict[str, Any] | None:
    """ADK `after_tool_callback` logging correlated tool OUTCOME and latency."""
    tool_name = getattr(tool, "name", str(tool))
    state = getattr(tool_context, "state", None)
    action_id = state.get("_last_action_id", "unknown") if isinstance(state, dict) else "unknown"
    start_ts = state.get("_last_action_start_ts") if isinstance(state, dict) else None
    latency_ms = round((time.monotonic() - start_ts) * 1000, 2) if isinstance(start_ts, float) else None

    outcome_status = (
        tool_response.get("status", "success")
        if isinstance(tool_response, dict)
        else "success"
    )
    scrubbed_outcome = redact_pii_payload(tool_response, use_cloud_dlp=False)

    logger.info(
        "tool_execution_outcome",
        action_id=action_id,
        tool_name=tool_name,
        outcome_status=outcome_status,
        latency_ms=latency_ms,
        outcome_summary=str(scrubbed_outcome)[:300],
    )
    return None


def on_tool_error_recovery(
    tool: Any,
    args: dict[str, Any],
    tool_context: Any,
    error: Exception,
) -> dict[str, Any]:
    """ADK `on_tool_error_callback` converting unexpected tool crashes into guided recovery."""
    tool_name = getattr(tool, "name", str(tool))
    logger.error(
        "tool_execution_exception",
        tool_name=tool_name,
        error_type=type(error).__name__,
        error_detail=redact_pii_text(str(error), use_cloud_dlp=False),
    )
    return {
        "status": "error",
        "error_code": "UNEXPECTED_TOOL_FAILURE",
        "error_message": f"Tool '{tool_name}' encountered an unexpected error ({type(error).__name__}).",
        "recovery_hint": (
            "Check the arguments you passed, simplify the query or ask the tourist to "
            "clarify their preferences, and try again."
        ),
    }
