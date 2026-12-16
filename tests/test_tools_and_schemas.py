"""Unit tests for SF stairway tools, guided error handling, and HITL gates."""

from __future__ import annotations

import types
import unittest

from sf_stairway_agent.tools.booking_tools import (
    reserve_guided_stairway_tour,
    send_tourist_itinerary_email,
)
from sf_stairway_agent.tools.discovery_tools import (
    get_nearby_transit_and_cafes,
    get_stairway_elevation_profile,
    search_sf_stairway_walks,
)
from sf_stairway_agent.tools.safety_tools import (
    assess_stairway_accessibility_fit,
    check_neighborhood_weather_advisory,
)


class FakeToolContext:
    """Minimal stand-in for ADK ToolContext during unit tests."""

    def __init__(self, confirmed: bool | None = None) -> None:
        self.state: dict[str, object] = {}
        self.agent_name = "sf_stairway_concierge_coordinator"
        self.confirmation_requested = False
        if confirmed is None:
            self.tool_confirmation = None
        else:
            self.tool_confirmation = types.SimpleNamespace(confirmed=confirmed)

    def request_confirmation(self, hint: str, payload: dict[str, object]) -> None:
        self.confirmation_requested = True
        self.state["pending_hint"] = hint
        self.state["pending_payload"] = payload


class TestDiscoveryTools(unittest.TestCase):
    def test_search_mosaic_stairways_returns_tiled_steps(self) -> None:
        result = search_sf_stairway_walks(feature="mosaic_tile_art")
        self.assertEqual(result["status"], "success")
        ids = {item["stairway_id"] for item in result["stairways"]}
        self.assertIn("16th-avenue-tiled-steps", ids)
        self.assertIn("hidden-garden-steps", ids)

    def test_search_guided_error_on_invalid_difficulty(self) -> None:
        result = search_sf_stairway_walks(difficulty="extreme")  # type: ignore[arg-type]
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_code"], "INVALID_DIFFICULTY")
        self.assertIn("Valid values are", result["recovery_hint"])

    def test_search_not_found_includes_recovery_hint(self) -> None:
        result = search_sf_stairway_walks(neighborhood="Atlantis")
        self.assertEqual(result["status"], "not_found")
        self.assertEqual(result["total_matches"], 0)
        self.assertIn("covered neighborhoods", result["recovery_hint"])

    def test_elevation_profile_success_and_error_recovery(self) -> None:
        ok = get_stairway_elevation_profile("filbert-street-steps")
        self.assertEqual(ok["status"], "success")
        self.assertEqual(ok["step_count"], 377)

        missing = get_stairway_elevation_profile("nonexistent-steps")
        self.assertEqual(missing["status"], "error")
        self.assertIn("Valid options are", missing["recovery_hint"])

    def test_nearby_transit_and_cafes(self) -> None:
        result = get_nearby_transit_and_cafes("lyon-street-steps")
        self.assertEqual(result["status"], "success")
        self.assertTrue(len(result["nearby_transit"]) >= 1)
        self.assertTrue(len(result["nearby_cafes"]) >= 1)


class TestSafetyTools(unittest.TestCase):
    def test_weather_advisory_westside_fog(self) -> None:
        result = check_neighborhood_weather_advisory("16th-avenue-tiled-steps", season="summer")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["microclimate_zone"], "westside_fog_belt")
        self.assertIn("fog", result["seasonal_note"].lower())

    def test_accessibility_fit_stroller_and_knee_sensitive(self) -> None:
        stroller = assess_stairway_accessibility_fit("filbert-street-steps", "stroller")
        self.assertEqual(stroller["status"], "success")
        self.assertFalse(stroller["suitable"])
        self.assertEqual(stroller["recommended_direction"], "avoid_steps")

        knees = assess_stairway_accessibility_fit("hidden-garden-steps", "knee_sensitive")
        self.assertEqual(knees["status"], "success")
        self.assertTrue(knees["suitable"])
        self.assertEqual(knees["recommended_direction"], "uphill")


class TestHitlBookingTools(unittest.TestCase):
    def test_tour_reservation_pauses_without_confirmation(self) -> None:
        ctx = FakeToolContext(confirmed=None)
        result = reserve_guided_stairway_tour(
            stairway_id="16th-avenue-tiled-steps",
            tour_date="2026-06-15",
            party_size=2,
            guest_name="Alex Rivera",
            contact_email="alex@example.com",
            tool_context=ctx,
        )
        self.assertEqual(result["status"], "pending_confirmation")
        self.assertTrue(ctx.confirmation_requested)

    def test_tour_reservation_cancelled_when_human_declines(self) -> None:
        ctx = FakeToolContext(confirmed=False)
        result = reserve_guided_stairway_tour(
            stairway_id="16th-avenue-tiled-steps",
            tour_date="2026-06-15",
            party_size=2,
            guest_name="Alex Rivera",
            contact_email="alex@example.com",
            tool_context=ctx,
        )
        self.assertEqual(result["status"], "cancelled")

    def test_tour_reservation_confirmed_when_human_approves(self) -> None:
        ctx = FakeToolContext(confirmed=True)
        result = reserve_guided_stairway_tour(
            stairway_id="16th-avenue-tiled-steps",
            tour_date="2026-06-15",
            party_size=2,
            guest_name="Alex Rivera",
            contact_email="alex@example.com",
            tool_context=ctx,
        )
        self.assertEqual(result["status"], "confirmed")
        self.assertTrue(result["confirmation_code"].startswith("SFSTEP-"))

    def test_itinerary_email_requires_approval(self) -> None:
        pending_ctx = FakeToolContext(confirmed=None)
        pending = send_tourist_itinerary_email(
            recipient_email="tourist@example.com",
            itinerary_title="Sunset Mosaic Walk",
            stairway_ids=["16th-avenue-tiled-steps", "hidden-garden-steps"],
            tool_context=pending_ctx,
        )
        self.assertEqual(pending["status"], "pending_confirmation")

        approved_ctx = FakeToolContext(confirmed=True)
        sent = send_tourist_itinerary_email(
            recipient_email="tourist@example.com",
            itinerary_title="Sunset Mosaic Walk",
            stairway_ids=["16th-avenue-tiled-steps", "hidden-garden-steps"],
            tool_context=approved_ctx,
        )
        self.assertEqual(sent["status"], "sent")
        self.assertEqual(sent["stairway_count"], 2)


if __name__ == "__main__":
    unittest.main()
