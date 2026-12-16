"""Trail Conditions & Accessibility specialist sub-agent (fast Flash model)."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from sf_stairway_agent.config import AppSettings
from sf_stairway_agent.prompts import CONDITIONS_SAFETY_INSTRUCTION
from sf_stairway_agent.security.guardrails import (
    after_tool_outcome_logger,
    before_model_guardrail,
    before_tool_guardrail,
    on_tool_error_recovery,
)
from sf_stairway_agent.tools.safety_tools import (
    assess_stairway_accessibility_fit,
    check_neighborhood_weather_advisory,
)


def create_conditions_safety_agent(settings: AppSettings) -> LlmAgent:
    """Creates the SF microclimate, fog/wind, and accessibility specialist."""
    return LlmAgent(
        name="conditions_safety_agent",
        model=settings.models.fast_model,
        description=(
            "Evaluates San Francisco neighborhood microclimates (fog, wind, rain) "
            "and checks stairway accessibility fit for strollers, knee sensitivity, "
            "and families."
        ),
        instruction=CONDITIONS_SAFETY_INSTRUCTION,
        tools=[
            check_neighborhood_weather_advisory,
            assess_stairway_accessibility_fit,
        ],
        output_key="safety_advisory",
        before_model_callback=before_model_guardrail,
        before_tool_callback=before_tool_guardrail,
        after_tool_callback=after_tool_outcome_logger,
        on_tool_error_callback=on_tool_error_recovery,
    )
