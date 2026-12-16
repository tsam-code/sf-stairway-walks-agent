"""Root ADK multi-agent orchestration, compaction, caching, plugins, and runner."""

from __future__ import annotations

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.plugins import LoggingPlugin, ReflectAndRetryToolPlugin
from google.adk.runners import Runner
from google.adk.tools import FunctionTool
from google.genai import types

from sf_stairway_agent.config import AppSettings, load_settings
from sf_stairway_agent.memory.session_memory import (
    build_persistent_memory_service,
    build_persistent_session_service,
    schedule_async_memory_consolidation,
)
from sf_stairway_agent.observability.logging_config import (
    configure_structured_logging,
    get_logger,
)
from sf_stairway_agent.observability.tracing import configure_distributed_tracing
from sf_stairway_agent.prompts import COORDINATOR_INSTRUCTION, GLOBAL_CONSTITUTION
from sf_stairway_agent.security.guardrails import (
    after_tool_outcome_logger,
    before_model_guardrail,
    before_tool_guardrail,
    on_tool_error_recovery,
)
from sf_stairway_agent.sub_agents.conditions_safety_agent import (
    create_conditions_safety_agent,
)
from sf_stairway_agent.sub_agents.itinerary_planner_agent import (
    create_itinerary_planner_agent,
)
from sf_stairway_agent.sub_agents.quality_critic_agent import (
    create_quality_critic_agent,
)
from sf_stairway_agent.sub_agents.route_discovery_agent import (
    create_route_discovery_agent,
)
from sf_stairway_agent.tools.booking_tools import (
    reserve_guided_stairway_tour,
    send_tourist_itinerary_email,
)

logger = get_logger(__name__)


def _build_safety_config() -> types.GenerateContentConfig:
    """Builds Gemini safety settings enforced alongside ADK callbacks."""
    return types.GenerateContentConfig(
        temperature=0.3,
        safety_settings=[
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            ),
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_HARASSMENT,
                threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            ),
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            ),
        ],
    )


def build_root_agent(settings: AppSettings | None = None) -> LlmAgent:
    """Constructs the SF Stairway Walks Coordinator and its specialist sub-agents."""
    resolved_settings = settings or load_settings()

    route_discovery_agent = create_route_discovery_agent(resolved_settings)
    conditions_safety_agent = create_conditions_safety_agent(resolved_settings)
    itinerary_planner_agent = create_itinerary_planner_agent(resolved_settings)
    quality_critic_agent = create_quality_critic_agent(resolved_settings)

    itinerary_pipeline = SequentialAgent(
        name="itinerary_pipeline",
        description=(
            "Generates a multi-stop San Francisco stairway walking itinerary using "
            "Gemini Pro and runs an automated safety/grounding critic check."
        ),
        sub_agents=[itinerary_planner_agent, quality_critic_agent],
    )

    # High-stakes mutating / external tools gated behind mandatory Human-in-the-Loop approval.
    reserve_tour_tool = FunctionTool(
        func=reserve_guided_stairway_tour,
        require_confirmation=True,
    )
    send_itinerary_tool = FunctionTool(
        func=send_tourist_itinerary_email,
        require_confirmation=True,
    )

    coordinator = LlmAgent(
        name="sf_stairway_concierge_coordinator",
        model=resolved_settings.models.fast_model,
        description=(
            "Lead San Francisco Stairway Walks Concierge that coordinates route "
            "discovery, microclimate/accessibility safety checks, multi-stop "
            "itinerary planning, and human-approved tour bookings."
        ),
        global_instruction=GLOBAL_CONSTITUTION,
        instruction=COORDINATOR_INSTRUCTION,
        sub_agents=[
            route_discovery_agent,
            conditions_safety_agent,
            itinerary_pipeline,
        ],
        tools=[reserve_tour_tool, send_itinerary_tool],
        generate_content_config=_build_safety_config(),
        before_model_callback=before_model_guardrail,
        before_tool_callback=before_tool_guardrail,
        after_tool_callback=after_tool_outcome_logger,
        on_tool_error_callback=on_tool_error_recovery,
        after_agent_callback=schedule_async_memory_consolidation,
    )
    return coordinator


def build_adk_app(settings: AppSettings | None = None) -> App:
    """Creates the ADK App wired with compaction, context caching, and AgentOps plugins."""
    resolved_settings = settings or load_settings()
    configure_structured_logging()
    configure_distributed_tracing(
        service_name=resolved_settings.app_name,
        project_id=resolved_settings.gcp_project_id,
        enable_cloud_trace=resolved_settings.enable_cloud_trace,
    )

    coordinator = build_root_agent(resolved_settings)
    adk_app = App(
        name=resolved_settings.app_name,
        root_agent=coordinator,
        events_compaction_config=EventsCompactionConfig(
            compaction_interval=resolved_settings.compaction_interval,
            overlap_size=resolved_settings.compaction_overlap_size,
        ),
        context_cache_config=ContextCacheConfig(
            min_tokens=2048,
            ttl_seconds=resolved_settings.context_cache_ttl_seconds,
            cache_intervals=10,
        ),
        plugins=[
            LoggingPlugin(),
            ReflectAndRetryToolPlugin(max_retries=2),
        ],
    )
    logger.info(
        "adk_app_initialized",
        app_name=resolved_settings.app_name,
        fast_model=resolved_settings.models.fast_model,
        planning_model=resolved_settings.models.planning_model,
    )
    return adk_app


def create_production_runner(settings: AppSettings | None = None) -> Runner:
    """Creates an ADK Runner backed by persistent session and Memory Bank services."""
    resolved_settings = settings or load_settings()
    adk_app = build_adk_app(resolved_settings)
    session_service = build_persistent_session_service(resolved_settings)
    memory_service = build_persistent_memory_service(resolved_settings)
    return Runner(
        app=adk_app,
        session_service=session_service,
        memory_service=memory_service,
    )


# Standard ADK entry points discovered by `adk web`, `adk api_server`, and `adk eval`.
_DEFAULT_SETTINGS = load_settings()
app = build_adk_app(_DEFAULT_SETTINGS)
root_agent = app.root_agent
