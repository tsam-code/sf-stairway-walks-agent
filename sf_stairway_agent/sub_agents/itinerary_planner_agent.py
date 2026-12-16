"""Senior Itinerary Planner sub-agent (Pro model with strict output schema)."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from sf_stairway_agent.config import AppSettings
from sf_stairway_agent.prompts import ITINERARY_PLANNER_INSTRUCTION
from sf_stairway_agent.schemas import CuratedWalkingItinerary
from sf_stairway_agent.security.guardrails import before_model_guardrail


def create_itinerary_planner_agent(settings: AppSettings) -> LlmAgent:
    """Creates the Pro-tier planner that synthesizes structured walking itineraries."""
    return LlmAgent(
        name="itinerary_planner_agent",
        model=settings.models.planning_model,
        description=(
            "Synthesizes multi-stop San Francisco stairway walking itineraries with "
            "realistic pacing, geographic ordering, and safety tips."
        ),
        instruction=ITINERARY_PLANNER_INSTRUCTION,
        output_schema=CuratedWalkingItinerary,
        output_key="draft_itinerary",
        include_contents="none",
        before_model_callback=before_model_guardrail,
    )
