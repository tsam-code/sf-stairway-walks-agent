"""Safety tools for San Francisco microclimate advisories and accessibility checks."""

from __future__ import annotations

from typing import Any, Literal

from sf_stairway_agent.data.stairways import MICROCLIMATE_ADVISORIES, SF_STAIRWAYS
from sf_stairway_agent.observability.tracing import traced_operation


def check_neighborhood_weather_advisory(
    stairway_id: str,
    season: Literal["spring", "summer", "fall", "winter"] = "summer",
) -> dict[str, Any]:
    """Returns San Francisco microclimate, fog, wind, and footwear guidance for a stairway.

    Use this tool before finalizing any itinerary so tourists dress in layers and
    understand neighborhood fog/wind patterns (e.g., Sunset fog vs. sunny bayside).

    Args:
        stairway_id: Canonical hyphenated stairway ID (e.g., "16th-avenue-tiled-steps").
        season: Travel season: "spring", "summer", "fall", or "winter".

    Returns:
        A dictionary containing:
            - status: "success" or "error".
            - stairway_id: Canonical stairway ID.
            - microclimate_zone: SF microclimate zone classification.
            - typical_temp_f: Expected temperature band in Fahrenheit.
            - wind_advisory: Wind and fog expectations.
            - footwear_note: Traction and handrail advice.
            - best_window: Recommended time of day for views and comfort.
            - seasonal_note: Extra seasonal note (e.g., winter rain slickness).
            - recovery_hint: Guidance if stairway_id or season is invalid.
    """
    with traced_operation(
        "tool.check_neighborhood_weather_advisory",
        stairway_id=stairway_id,
        season=season,
    ):
        try:
            valid_seasons = {"spring", "summer", "fall", "winter"}
            if season not in valid_seasons:
                return {
                    "status": "error",
                    "error_code": "INVALID_SEASON",
                    "error_message": f"Unsupported season '{season}'.",
                    "recovery_hint": (
                        "Valid values are: spring, summer, fall, winter. "
                        "Please retry with one of those four seasons."
                    ),
                }

            entry = SF_STAIRWAYS.get(stairway_id.strip().lower())
            if entry is None:
                return {
                    "status": "error",
                    "error_code": "STAIRWAY_NOT_FOUND",
                    "error_message": f"Stairway '{stairway_id}' does not exist in the catalog.",
                    "recovery_hint": (
                        "Please call search_sf_stairway_walks first to look up a valid "
                        "stairway_id."
                    ),
                }

            zone = entry["microclimate_zone"]
            advisory = MICROCLIMATE_ADVISORIES[zone]
            seasonal_notes = {
                "spring": "Wildflowers and neighborhood gardens are in peak bloom; light rain possible.",
                "summer": "Classic SF marine fog ('Karl the Fog') often blankets westside steps after 3 PM; pack a light jacket.",
                "fall": "Warmest, clearest visibility of the year—ideal for sunset climbs and Bay views.",
                "winter": "Expect periodic rain; wooden planks and ceramic tiles become slippery when wet.",
            }

            return {
                "status": "success",
                "stairway_id": entry["stairway_id"],
                "neighborhood": entry["neighborhood"],
                "microclimate_zone": zone,
                "season": season,
                "typical_temp_f": advisory["typical_temp_f"],
                "wind_advisory": advisory["wind_advisory"],
                "footwear_note": advisory["footwear_note"],
                "best_window": advisory["best_window"],
                "seasonal_note": seasonal_notes[season],
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "WEATHER_ADVISORY_FAILED",
                "error_message": f"Weather advisory lookup failed: {type(exc).__name__}.",
                "recovery_hint": "Please check stairway_id and season and try again.",
            }


def assess_stairway_accessibility_fit(
    stairway_id: str,
    mobility_profile: Literal[
        "stroller",
        "knee_sensitive",
        "casual_walker",
        "avid_hiker",
        "family_with_young_kids",
    ],
) -> dict[str, Any]:
    """Evaluates whether a specific stairway fits a tourist's mobility profile.

    Use this tool whenever a tourist mentions knee sensitivity, strollers, young
    children, or moderate/low fitness preferences.

    Args:
        stairway_id: Canonical hyphenated stairway ID (e.g., "filbert-street-steps").
        mobility_profile: Tourist mobility category: "stroller", "knee_sensitive",
            "casual_walker", "avid_hiker", or "family_with_young_kids".

    Returns:
        A dictionary containing:
            - status: "success" or "error".
            - stairway_id: Canonical stairway ID.
            - mobility_profile: Evaluated mobility profile.
            - suitable: Boolean indicating whether the stairway is a safe match.
            - recommended_direction: "uphill", "downhill", "round_trip", or "avoid_steps".
            - guidance: Practical safety explanation.
            - easier_alternatives: Suggested easier stairways when unsuitable.
            - recovery_hint: Guidance on invalid inputs.
    """
    with traced_operation(
        "tool.assess_stairway_accessibility_fit",
        stairway_id=stairway_id,
        mobility_profile=mobility_profile,
    ):
        try:
            valid_profiles = {
                "stroller",
                "knee_sensitive",
                "casual_walker",
                "avid_hiker",
                "family_with_young_kids",
            }
            if mobility_profile not in valid_profiles:
                return {
                    "status": "error",
                    "error_code": "INVALID_MOBILITY_PROFILE",
                    "error_message": f"Unsupported mobility_profile '{mobility_profile}'.",
                    "recovery_hint": (
                        "Valid values are: " + ", ".join(sorted(valid_profiles)) + ". "
                        "Ask the tourist to clarify their mobility needs and retry."
                    ),
                }

            entry = SF_STAIRWAYS.get(stairway_id.strip().lower())
            if entry is None:
                return {
                    "status": "error",
                    "error_code": "STAIRWAY_NOT_FOUND",
                    "error_message": f"Stairway '{stairway_id}' was not found.",
                    "recovery_hint": (
                        "Call search_sf_stairway_walks to find a valid stairway_id first."
                    ),
                }

            easier_alternatives = [
                item["stairway_id"]
                for item in SF_STAIRWAYS.values()
                if item["difficulty"] == "easy"
            ]

            if mobility_profile == "stroller":
                return {
                    "status": "success",
                    "stairway_id": entry["stairway_id"],
                    "mobility_profile": mobility_profile,
                    "suitable": False,
                    "recommended_direction": "avoid_steps",
                    "guidance": (
                        f"{entry['name']} has {entry['step_count']} steps without a ramp. "
                        "View the mosaic base from street level or use a baby carrier instead of a stroller."
                    ),
                    "easier_alternatives": easier_alternatives,
                }

            if mobility_profile == "knee_sensitive":
                if entry["difficulty"] == "challenging":
                    return {
                        "status": "success",
                        "stairway_id": entry["stairway_id"],
                        "mobility_profile": mobility_profile,
                        "suitable": False,
                        "recommended_direction": "avoid_steps",
                        "guidance": (
                            f"{entry['name']} has {entry['step_count']} steep steps "
                            f"({entry['steep_grade_pct']}% grade), which can strain knees."
                        ),
                        "easier_alternatives": easier_alternatives,
                    }
                return {
                    "status": "success",
                    "stairway_id": entry["stairway_id"],
                    "mobility_profile": mobility_profile,
                    "suitable": True,
                    "recommended_direction": "uphill",
                    "guidance": (
                        "Walking uphill at a slow pace is generally gentler on knees than "
                        "descending; take Muni or rideshare back down from the top."
                    ),
                    "easier_alternatives": easier_alternatives,
                }

            if mobility_profile == "family_with_young_kids" and entry["difficulty"] == "challenging":
                return {
                    "status": "success",
                    "stairway_id": entry["stairway_id"],
                    "mobility_profile": mobility_profile,
                    "suitable": False,
                    "recommended_direction": "avoid_steps",
                    "guidance": (
                        f"{entry['name']} ({entry['step_count']} steps) may tire young kids. "
                        "Consider a shorter mosaic or slide stairway instead."
                    ),
                    "easier_alternatives": ["hidden-garden-steps", "esmeralda-slide-steps", "vulcan-stairway"],
                }

            return {
                "status": "success",
                "stairway_id": entry["stairway_id"],
                "mobility_profile": mobility_profile,
                "suitable": True,
                "recommended_direction": "round_trip" if entry["difficulty"] == "easy" else "uphill",
                "guidance": (
                    f"{entry['name']} ({entry['step_count']} steps, {entry['difficulty']}) "
                    "is a good fit. Handrails are available along the climb."
                ),
                "easier_alternatives": [],
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "ACCESSIBILITY_CHECK_FAILED",
                "error_message": f"Accessibility check failed: {type(exc).__name__}.",
                "recovery_hint": "Please verify stairway_id and mobility_profile and try again.",
            }
