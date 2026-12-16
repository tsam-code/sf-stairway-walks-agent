# San Francisco Stairway Walks Concierge Agent

A multi-agent **Google Agent Development Kit (ADK)** concierge that helps tourists discover, plan, and safely navigate San Francisco's iconic public stairway walks (16th Avenue Tiled Steps, Hidden Garden Steps, Filbert & Greenwich Steps, Lyon Street Steps, Vulcan Stairway, and more).

## Problem & Solution

San Francisco has hundreds of hidden hillside stairways, but tourists struggle to combine them into safe, realistic walking routes that account for steep elevation grades, neighborhood microclimates (westside marine fog vs. sunny bayside hills), Muni transit links, and mobility needs.

This project solves that with a **Coordinator + Specialist Multi-Agent Architecture** built with AgentOps best practices:

```text
User Request
   │
   ▼
[before_model_guardrail: prompt-injection block + PII scrub]
   │
   ▼
sf_stairway_concierge_coordinator (gemini-2.5-flash)
   ├── route_discovery_agent (gemini-2.5-flash)
   │      ├── search_sf_stairway_walks
   │      ├── get_stairway_elevation_profile
   │      └── get_nearby_transit_and_cafes
   ├── conditions_safety_agent (gemini-2.5-flash)
   │      ├── check_neighborhood_weather_advisory
   │      └── assess_stairway_accessibility_fit
   ├── itinerary_pipeline (SequentialAgent)
   │      ├── 1. itinerary_planner_agent (gemini-2.5-pro, CuratedWalkingItinerary)
   │      └── 2. quality_critic_agent (gemini-2.5-flash, ItineraryCritiqueReport)
   └── HITL Tools (FunctionTool(..., require_confirmation=True))
          ├── reserve_guided_stairway_tour
          └── send_tourist_itinerary_email
   │
   ▼
[after_agent_callback: async asyncio.create_task -> PII scrub -> VertexAiMemoryBankService]
```

## AgentOps Architecture Highlights

- **Tool & Interface Design:** Google-style docstrings (`Args:`/`Returns:`), domain-specific `verb_object` names, strict Pydantic + `Literal`/`Enum` schemas (`sf_stairway_agent/schemas.py`), guided error responses with `recovery_hint`, `on_tool_error_callback`, and ADK `ReflectAndRetryToolPlugin`.
- **Context & Memory:** Constitutional system prompts (`sf_stairway_agent/prompts.py`), ADK `EventsCompactionConfig` + `ContextCacheConfig`, persistent `VertexAiSessionService` / `DatabaseSessionService` + `VertexAiMemoryBankService`, and off-path async memory consolidation (`asyncio.create_task` in `after_agent_callback`).
- **Orchestration & Logic:** Coordinator + `SequentialAgent` (Planner + Self-Evaluation Critic), config-driven model routing (`gemini-2.5-flash` vs. `gemini-2.5-pro`), enforced `before_model_callback` & `before_tool_callback` guardrails, Gemini `safety_settings`, and mandatory Human-in-the-Loop confirmation (`require_confirmation=True`) for bookings and outbound emails.
- **Observability & Tracing:** Structured JSON logging (`structlog` / Google Cloud Logging / ADK `LoggingPlugin`), correlated intent-vs.-outcome logging (`before_tool_callback` + `after_tool_callback`), OpenTelemetry `CloudTraceSpanExporter` + `AdkApp(enable_tracing=True)`, and active PII redaction (Cloud DLP `deidentify_content` + regex defense-in-depth).
- **Infrastructure & CI/CD:** Golden ADK evaluation dataset (`tests/eval_data/golden.evalset.json` + `test_config.json` + `AgentEvaluator.evaluate`), Terraform IaC (`terraform/main.tf`), `Dockerfile`, GitHub Actions CI (`.github/workflows/ci.yml`), and Google Cloud Secret Manager (`sf_stairway_agent/security/secrets.py`).

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Fill in your own GCP project settings (never commit .env)
```

### Run Unit Tests

```bash
pytest tests/test_tools_and_schemas.py tests/test_guardrails_and_pii.py -v
```

### Run Golden Evaluation Suite

```bash
adk eval sf_stairway_agent tests/eval_data/golden.evalset.json \
  --config_file_path tests/eval_data/test_config.json
```

### Run Locally with ADK Web UI & Cloud Trace

```bash
adk web --trace_to_cloud --session_service_uri="$SESSION_DATABASE_URL" .
```

### Provision & Deploy on Google Cloud

```bash
cd terraform && terraform init && terraform plan -var="project_id=$GOOGLE_CLOUD_PROJECT"
```

Or deploy directly via ADK CLI:

```bash
make deploy-cloudrun
# or
make deploy-agent-engine
```
