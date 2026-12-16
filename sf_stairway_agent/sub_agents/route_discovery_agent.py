"""Route Discovery specialist sub-agent (fast Flash model)."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from sf_stairway_agent.config import AppSettings
from sf_stairway_agent.prompts import ROUTE_DISCOVERY_INSTRUCTION
from sf_stairway_agent.security.guardrails import (
    after_tool_outcome_logger,
    before_model_guardrail,
    before_tool_guardrail,
    on_tool_error_recovery,
)
from sf_stairway_agent.tools.discovery_tools import (
    get_nearby_transit_and_cafes,
    get_stairway_elevation_profile,
    search_sf_stairway_walks,
)


def create_route_discovery_agent(settings: AppSettings) -> LlmAgent:
    """Creates the fast stairway search, elevation, and transit lookup specialist."""
    return LlmAgent(
        name="route_discovery_agent",
        model=settings.models.fast_model,
        description=(
            "Searches San Francisco public stairways by neighborhood, difficulty, "
            "scenic features, or step count, and looks up elevation profiles and "
            "nearby Muni transit or cafes."
        ),
        instruction=ROUTE_DISCOVERY_INSTRUCTION,
        tools=[
            search_sf_stairway_walks,
            get_stairway_elevation_profile,
            get_nearby_transit_and_cafes,
        ],
        output_key="discovered_stairways",
        before_model_callback=before_model_guardrail,
        before_tool_callback=before_tool_guardrail,
        after_tool_callback=after_tool_outcome_logger,
        on_tool_error_callback=on_tool_error_recovery,
    )
