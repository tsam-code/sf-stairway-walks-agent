"""Explicit Pydantic input and output schemas for SF Stairway Walks Agent."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DifficultyLevel(str, Enum):
    """Supported physical difficulty tiers for San Francisco stairway walks."""

    EASY = "easy"
    MODERATE = "moderate"
    CHALLENGING = "challenging"


class NeighborhoodName(str, Enum):
    """Canonical San Francisco neighborhoods covered by the stairway catalog."""

    GOLDEN_GATE_HEIGHTS = "Golden Gate Heights"
    INNER_SUNSET = "Inner Sunset"
    PACIFIC_HEIGHTS = "Pacific Heights"
    TELEGRAPH_HILL = "Telegraph Hill"
    CASTRO = "Castro"
    CORONA_HEIGHTS = "Corona Heights"
    BERNAL_HEIGHTS = "Bernal Heights"
    RUSSIAN_HILL = "Russian Hill"
    POTRERO_HILL = "Potrero Hill"
    NOE_VALLEY = "Noe Valley"


class StairwayFeature(str, Enum):
    """Notable scenic or cultural features tourists filter on."""

    MOSAIC_TILE_ART = "mosaic_tile_art"
    PANORAMIC_VIEWS = "panoramic_views"
    LUSH_GARDENS = "lush_gardens"
    WILD_PARROTS = "wild_parrots"
    HISTORIC_ARCHITECTURE = "historic_architecture"
    SUNSET_SPOT = "sunset_spot"
    FAMILY_FRIENDLY = "family_friendly"


class StairwaySearchRequest(BaseModel):
    """Validated query parameters for searching San Francisco stairway walks."""

    neighborhood: str | None = Field(
        default=None,
        max_length=80,
        description="Optional SF neighborhood name (e.g., 'Telegraph Hill', 'Inner Sunset').",
    )
    difficulty: DifficultyLevel | None = Field(
        default=None,
        description="Optional difficulty filter: easy, moderate, or challenging.",
    )
    feature: StairwayFeature | None = Field(
        default=None,
        description="Optional highlight feature such as mosaic_tile_art or panoramic_views.",
    )
    max_steps: int | None = Field(
        default=None,
        ge=20,
        le=1000,
        description="Optional upper bound on total stair count (20 to 1000).",
    )


class StairwaySummary(BaseModel):
    """Structured summary of a single San Francisco public stairway."""

    stairway_id: str = Field(..., pattern=r"^[a-z0-9-]+$")
    name: str = Field(..., min_length=3, max_length=120)
    neighborhood: str
    step_count: int = Field(..., ge=1)
    elevation_gain_feet: int = Field(..., ge=0)
    difficulty: DifficultyLevel
    features: list[StairwayFeature]
    start_address: str
    highlights: str


class StairwaySearchResponse(BaseModel):
    """Structured search result envelope returned to the LLM."""

    status: Literal["success", "not_found", "error"]
    total_matches: int = Field(..., ge=0)
    stairways: list[StairwaySummary] = Field(default_factory=list)
    recovery_hint: str | None = None


class GuidedTourReservationRequest(BaseModel):
    """Validated input schema for reserving a guided SF stairway walking tour."""

    stairway_id: str = Field(
        ...,
        pattern=r"^[a-z0-9-]+$",
        description="Canonical stairway ID (e.g., '16th-avenue-tiled-steps').",
    )
    tour_date: str = Field(
        ...,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="Tour date in ISO format YYYY-MM-DD.",
    )
    party_size: int = Field(
        ...,
        ge=1,
        le=12,
        description="Number of tourists in the group (1 to 12).",
    )
    guest_name: str = Field(
        ...,
        min_length=2,
        max_length=80,
        description="Primary guest name for the reservation.",
    )
    contact_email: str = Field(
        ...,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        description="Guest email address for confirmation receipt.",
    )

    @field_validator("guest_name")
    @classmethod
    def strip_guest_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("guest_name must contain at least 2 non-whitespace characters.")
        return cleaned


class ItineraryStop(BaseModel):
    """Single stop inside a structured stairway walking itinerary."""

    order: int = Field(..., ge=1)
    stairway_id: str
    stairway_name: str
    neighborhood: str
    estimated_minutes: int = Field(..., ge=5, le=240)
    recommended_direction: Literal["uphill", "downhill", "round_trip"]
    transit_tip: str


class CuratedWalkingItinerary(BaseModel):
    """Structured output schema for the Itinerary Planner agent."""

    title: str = Field(..., min_length=5, max_length=120)
    difficulty_rating: DifficultyLevel
    total_estimated_steps: int = Field(..., ge=0)
    total_estimated_minutes: int = Field(..., ge=15)
    stops: list[ItineraryStop] = Field(..., min_length=1)
    packing_and_safety_tips: list[str] = Field(..., min_length=1)
    best_time_of_day: str


class ItineraryCritiqueReport(BaseModel):
    """Structured self-evaluation schema produced by the Quality Critic agent."""

    approved: bool
    safety_check_passed: bool
    pacing_check_passed: bool
    grounding_check_passed: bool
    issues_found: list[str] = Field(default_factory=list)
    revision_instructions: str = ""
