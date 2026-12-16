"""Self-evaluation Quality & Safety Critic sub-agent (fast Flash model)."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from sf_stairway_agent.config import AppSettings
from sf_stairway_agent.prompts import QUALITY_CRITIC_INSTRUCTION
from sf_stairway_agent.schemas import ItineraryCritiqueReport
from sf_stairway_agent.security.guardrails import before_model_guardrail


def create_quality_critic_agent(settings: AppSettings) -> LlmAgent:
    """Creates the self-evaluation critic that validates drafted itineraries."""
    return LlmAgent(
        name="quality_critic_agent",
        model=settings.models.fast_model,
        description=(
            "Performs automated self-evaluation of drafted SF stairway itineraries "
            "for safety, pacing realism, and catalog grounding."
        ),
        instruction=QUALITY_CRITIC_INSTRUCTION,
        output_schema=ItineraryCritiqueReport,
        output_key="critique_report",
        include_contents="none",
        before_model_callback=before_model_guardrail,
    )
