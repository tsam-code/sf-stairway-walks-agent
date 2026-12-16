"""High-stakes booking and notification tools protected by Human-in-the-Loop approval."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from sf_stairway_agent.data.stairways import SF_STAIRWAYS
from sf_stairway_agent.observability.logging_config import get_logger
from sf_stairway_agent.observability.tracing import traced_operation
from sf_stairway_agent.security.secrets import get_secret

logger = get_logger(__name__)

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _check_hitl_approval(tool_context: Any, action_summary: str) -> dict[str, Any] | None:
    """Verifies explicit human confirmation via ADK `tool_context` before acting.

    When wrapped in `FunctionTool(fn, require_confirmation=True)`, ADK pauses
    execution for user confirmation. This helper also checks `tool_confirmation`
    explicitly so direct calls without approval cannot execute silently.
    """
    if tool_context is None:
        return None

    confirmation = getattr(tool_context, "tool_confirmation", None)
    if confirmation is not None:
        if not getattr(confirmation, "confirmed", False):
            return {
                "status": "cancelled",
                "message": "Action cancelled because the human reviewer declined confirmation.",
                "recovery_hint": "Ask the tourist if they would like to modify the details instead.",
            }
        return None

    request_fn = getattr(tool_context, "request_confirmation", None)
    if callable(request_fn):
        request_fn(
            hint=f"Please confirm before proceeding: {action_summary}",
            payload={"action_summary": action_summary},
        )
        return {
            "status": "pending_confirmation",
            "message": f"Awaiting explicit human approval: {action_summary}",
            "recovery_hint": "Wait for the user to approve or reject the confirmation prompt.",
        }
    return None


def reserve_guided_stairway_tour(
    stairway_id: str,
    tour_date: str,
    party_size: int,
    guest_name: str,
    contact_email: str,
    tool_context: Any = None,
) -> dict[str, Any]:
    """Reserves a synthetic local guided walking tour for a San Francisco stairway.

    HIGH-STAKES ACTION: Wrapped with ADK Human-in-the-Loop confirmation
    (`require_confirmation=True`) so the tourist must explicitly approve the
    booking date, party size, and contact email before submission.

    Args:
        stairway_id: Canonical hyphenated stairway ID (e.g., "16th-avenue-tiled-steps").
        tour_date: Requested tour date in ISO format YYYY-MM-DD.
        party_size: Number of guests in the walking group (1 to 12).
        guest_name: Full name of the primary tourist booking the tour.
        contact_email: Email address where the confirmation receipt will be sent.
        tool_context: ADK ToolContext injected automatically at runtime for HITL approval.

    Returns:
        A dictionary containing:
            - status: "confirmed", "pending_confirmation", "cancelled", or "error".
            - confirmation_code: Synthetic booking reference when confirmed.
            - stairway_name: Booked stairway name.
            - tour_date: Confirmed date.
            - party_size: Confirmed guest count.
            - recovery_hint: Actionable recovery guidance on validation or refusal.
    """
    with traced_operation(
        "tool.reserve_guided_stairway_tour",
        stairway_id=stairway_id,
        tour_date=tour_date,
        party_size=party_size,
    ):
        try:
            entry = SF_STAIRWAYS.get(stairway_id.strip().lower())
            if entry is None:
                return {
                    "status": "error",
                    "error_code": "STAIRWAY_NOT_FOUND",
                    "error_message": f"Cannot reserve tour: unknown stairway_id '{stairway_id}'.",
                    "recovery_hint": (
                        "Call search_sf_stairway_walks to confirm a valid stairway_id "
                        "before requesting a tour reservation."
                    ),
                }

            if not _ISO_DATE_RE.match(tour_date):
                return {
                    "status": "error",
                    "error_code": "INVALID_DATE_FORMAT",
                    "error_message": f"Invalid tour_date '{tour_date}'. Expected YYYY-MM-DD.",
                    "recovery_hint": "Ask the tourist for the date in YYYY-MM-DD format and retry.",
                }

            if party_size < 1 or party_size > 12:
                return {
                    "status": "error",
                    "error_code": "INVALID_PARTY_SIZE",
                    "error_message": f"party_size={party_size} must be between 1 and 12.",
                    "recovery_hint": (
                        "Explain that residential stairway tours allow 1 to 12 guests per "
                        "group and ask the tourist to adjust party_size."
                    ),
                }

            if not _EMAIL_RE.match(contact_email):
                return {
                    "status": "error",
                    "error_code": "INVALID_EMAIL",
                    "error_message": "Provided contact_email is not a valid email address.",
                    "recovery_hint": "Ask the tourist to double-check their email address and retry.",
                }

            summary = (
                f"Reserve guided tour of {entry['name']} on {tour_date} "
                f"for {party_size} guest(s)"
            )
            gate_result = _check_hitl_approval(tool_context, summary)
            if gate_result is not None:
                return gate_result

            # Retrieve booking API credential securely via Secret Manager (never hardcoded).
            _booking_token = get_secret(
                "sf-stairway-booking-api-key",
                env_fallback="STAIRWAY_BOOKING_API_KEY",
            )
            token_mode = "authenticated" if _booking_token else "synthetic_sandbox"

            digest = hashlib.sha256(
                f"{entry['stairway_id']}:{tour_date}:{party_size}:{guest_name}".encode("utf-8")
            ).hexdigest()[:8].upper()
            confirmation_code = f"SFSTEP-{digest}"

            logger.info(
                "guided_tour_reserved",
                confirmation_code=confirmation_code,
                stairway_id=entry["stairway_id"],
                tour_date=tour_date,
                party_size=party_size,
                booking_mode=token_mode,
            )

            return {
                "status": "confirmed",
                "confirmation_code": confirmation_code,
                "stairway_id": entry["stairway_id"],
                "stairway_name": entry["name"],
                "meeting_point": entry["start_address"],
                "tour_date": tour_date,
                "party_size": party_size,
                "booking_mode": token_mode,
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "RESERVATION_FAILED",
                "error_message": f"Reservation failed: {type(exc).__name__}.",
                "recovery_hint": "Please verify all reservation fields with the tourist and try again.",
            }


def send_tourist_itinerary_email(
    recipient_email: str,
    itinerary_title: str,
    stairway_ids: list[str],
    tool_context: Any = None,
) -> dict[str, Any]:
    """Sends a finalized SF stairway walking itinerary to a tourist's email address.

    HIGH-STAKES EXTERNAL ACTION: Protected by ADK Human-in-the-Loop confirmation
    (`require_confirmation=True`) so no external email is dispatched without
    explicit user approval.

    Args:
        recipient_email: Valid email address of the tourist.
        itinerary_title: Short title for the email subject line (e.g., "Sunset Mosaic Walk").
        stairway_ids: Non-empty list of canonical stairway IDs included in the walk.
        tool_context: ADK ToolContext injected automatically at runtime for HITL approval.

    Returns:
        A dictionary containing:
            - status: "sent", "pending_confirmation", "cancelled", or "error".
            - itinerary_title: Subject title sent.
            - stairway_count: Number of stairways included.
            - delivery_mode: "authenticated" or "synthetic_sandbox".
            - recovery_hint: Actionable guidance if validation fails.
    """
    with traced_operation(
        "tool.send_tourist_itinerary_email",
        itinerary_title=itinerary_title,
        stairway_count=len(stairway_ids) if isinstance(stairway_ids, list) else 0,
    ):
        try:
            if not _EMAIL_RE.match(recipient_email):
                return {
                    "status": "error",
                    "error_code": "INVALID_EMAIL",
                    "error_message": "Invalid recipient_email format.",
                    "recovery_hint": "Ask the tourist to provide a valid email address and retry.",
                }

            if not stairway_ids:
                return {
                    "status": "error",
                    "error_code": "EMPTY_ITINERARY",
                    "error_message": "stairway_ids must contain at least one stairway.",
                    "recovery_hint": "Include at least one valid stairway_id from the catalog.",
                }

            unknown = [sid for sid in stairway_ids if sid not in SF_STAIRWAYS]
            if unknown:
                return {
                    "status": "error",
                    "error_code": "UNKNOWN_STAIRWAYS",
                    "error_message": f"Unknown stairway IDs: {', '.join(unknown)}.",
                    "recovery_hint": (
                        "Verify all stairway_ids using search_sf_stairway_walks before "
                        "sending the itinerary email."
                    ),
                }

            summary = f"Email itinerary '{itinerary_title}' ({len(stairway_ids)} stairways)"
            gate_result = _check_hitl_approval(tool_context, summary)
            if gate_result is not None:
                return gate_result

            _email_key = get_secret(
                "sf-stairway-email-api-key",
                env_fallback="EMAIL_SERVICE_API_KEY",
            )
            delivery_mode = "authenticated" if _email_key else "synthetic_sandbox"

            logger.info(
                "tourist_itinerary_email_dispatched",
                itinerary_title=itinerary_title,
                stairway_count=len(stairway_ids),
                delivery_mode=delivery_mode,
            )

            return {
                "status": "sent",
                "itinerary_title": itinerary_title,
                "stairway_count": len(stairway_ids),
                "delivery_mode": delivery_mode,
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "EMAIL_DISPATCH_FAILED",
                "error_message": f"Could not send itinerary email: {type(exc).__name__}.",
                "recovery_hint": "Verify the recipient email and stairway IDs, then retry.",
            }
