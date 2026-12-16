"""Discovery tools for finding San Francisco stairways, elevations, and transit."""

from __future__ import annotations

from typing import Any, Literal

from sf_stairway_agent.data.stairways import SF_STAIRWAYS
from sf_stairway_agent.observability.tracing import traced_operation


def search_sf_stairway_walks(
    neighborhood: str | None = None,
    difficulty: Literal["easy", "moderate", "challenging"] | None = None,
    feature: Literal[
        "mosaic_tile_art",
        "panoramic_views",
        "lush_gardens",
        "wild_parrots",
        "historic_architecture",
        "sunset_spot",
        "family_friendly",
    ]
    | None = None,
    max_steps: int | None = None,
) -> dict[str, Any]:
    """Searches the curated San Francisco public stairway catalog using optional filters.

    Use this tool whenever a tourist wants stairway walk recommendations by
    neighborhood, physical difficulty, scenic highlight, or step-count budget.

    Args:
        neighborhood: Optional SF neighborhood name (case-insensitive substring
            match, e.g., "Telegraph Hill", "Inner Sunset", "Pacific Heights").
        difficulty: Optional physical effort tier: "easy", "moderate", or
            "challenging".
        feature: Optional scenic highlight filter: "mosaic_tile_art",
            "panoramic_views", "lush_gardens", "wild_parrots",
            "historic_architecture", "sunset_spot", or "family_friendly".
        max_steps: Optional maximum number of steps (must be between 20 and 1000).

    Returns:
        A dictionary containing:
            - status: "success", "not_found", or "error".
            - total_matches: Count of matching stairways.
            - stairways: List of matching stairway summaries sorted by step count.
            - recovery_hint: Actionable guidance if no matches or invalid input.
    """
    with traced_operation(
        "tool.search_sf_stairway_walks",
        neighborhood=neighborhood,
        difficulty=difficulty,
        feature=feature,
        max_steps=max_steps,
    ):
        try:
            valid_difficulties = {"easy", "moderate", "challenging"}
            if difficulty is not None and difficulty not in valid_difficulties:
                return {
                    "status": "error",
                    "error_code": "INVALID_DIFFICULTY",
                    "error_message": f"Unsupported difficulty '{difficulty}'.",
                    "recovery_hint": (
                        "Valid values are: easy, moderate, challenging. "
                        "Retry with one of those difficulty levels or omit the filter."
                    ),
                }

            valid_features = {
                "mosaic_tile_art",
                "panoramic_views",
                "lush_gardens",
                "wild_parrots",
                "historic_architecture",
                "sunset_spot",
                "family_friendly",
            }
            if feature is not None and feature not in valid_features:
                return {
                    "status": "error",
                    "error_code": "INVALID_FEATURE",
                    "error_message": f"Unsupported feature '{feature}'.",
                    "recovery_hint": (
                        "Valid values are: " + ", ".join(sorted(valid_features)) + ". "
                        "Please retry with a valid feature or omit the feature filter."
                    ),
                }

            if max_steps is not None and (max_steps < 20 or max_steps > 1000):
                return {
                    "status": "error",
                    "error_code": "INVALID_MAX_STEPS",
                    "error_message": f"max_steps={max_steps} is out of valid bounds (20-1000).",
                    "recovery_hint": (
                        "Please provide max_steps between 20 and 1000, or omit max_steps "
                        "to see all stairway lengths."
                    ),
                }

            matches: list[dict[str, Any]] = []
            for entry in SF_STAIRWAYS.values():
                if neighborhood and neighborhood.lower() not in entry["neighborhood"].lower():
                    continue
                if difficulty and entry["difficulty"] != difficulty:
                    continue
                if feature and feature not in entry["features"]:
                    continue
                if max_steps is not None and entry["step_count"] > max_steps:
                    continue
                matches.append(
                    {
                        "stairway_id": entry["stairway_id"],
                        "name": entry["name"],
                        "neighborhood": entry["neighborhood"],
                        "step_count": entry["step_count"],
                        "elevation_gain_feet": entry["elevation_gain_feet"],
                        "difficulty": entry["difficulty"],
                        "features": entry["features"],
                        "start_address": entry["start_address"],
                        "highlights": entry["highlights"],
                    }
                )

            matches.sort(key=lambda item: item["step_count"])
            if not matches:
                available_neighborhoods = sorted(
                    {item["neighborhood"] for item in SF_STAIRWAYS.values()}
                )
                return {
                    "status": "not_found",
                    "total_matches": 0,
                    "stairways": [],
                    "recovery_hint": (
                        "No SF stairways matched all filters. Try removing one constraint "
                        "(e.g., max_steps or feature) or searching one of these covered "
                        f"neighborhoods: {', '.join(available_neighborhoods)}."
                    ),
                }

            return {
                "status": "success",
                "total_matches": len(matches),
                "stairways": matches,
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "SEARCH_FAILED",
                "error_message": f"Failed to search stairways: {type(exc).__name__}.",
                "recovery_hint": "Please check your search filters and try again.",
            }


def get_stairway_elevation_profile(stairway_id: str) -> dict[str, Any]:
    """Retrieves detailed step count, elevation gain, slope grade, and surface info.

    Use this tool when a tourist wants to know how steep a specific stairway is,
    whether it has handrails, or what surface material to expect.

    Args:
        stairway_id: Canonical hyphenated stairway ID (e.g., "filbert-street-steps",
            "16th-avenue-tiled-steps").

    Returns:
        A dictionary containing:
            - status: "success" or "error".
            - stairway_id: Canonical ID of the stairway.
            - name: Human-readable stairway name.
            - step_count: Total steps.
            - elevation_gain_feet: Vertical climb in feet.
            - steep_grade_pct: Approximate slope percentage.
            - handrails: Boolean indicating handrail availability.
            - surface: Construction material description.
            - estimated_climb_minutes: Typical uphill walking time in minutes.
            - recovery_hint: Valid IDs if the requested stairway_id is not found.
    """
    with traced_operation("tool.get_stairway_elevation_profile", stairway_id=stairway_id):
        try:
            entry = SF_STAIRWAYS.get(stairway_id.strip().lower())
            if entry is None:
                valid_ids = ", ".join(sorted(SF_STAIRWAYS.keys()))
                return {
                    "status": "error",
                    "error_code": "STAIRWAY_NOT_FOUND",
                    "error_message": f"Unknown stairway_id '{stairway_id}'.",
                    "recovery_hint": (
                        f"Valid options are: {valid_ids}. Call search_sf_stairway_walks "
                        "first if you only have a neighborhood or landmark name."
                    ),
                }

            estimated_climb_minutes = max(8, round(entry["step_count"] / 15))
            return {
                "status": "success",
                "stairway_id": entry["stairway_id"],
                "name": entry["name"],
                "neighborhood": entry["neighborhood"],
                "step_count": entry["step_count"],
                "elevation_gain_feet": entry["elevation_gain_feet"],
                "steep_grade_pct": entry["steep_grade_pct"],
                "handrails": entry["handrails"],
                "surface": entry["surface"],
                "estimated_climb_minutes": estimated_climb_minutes,
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "ELEVATION_LOOKUP_FAILED",
                "error_message": f"Could not load elevation profile: {type(exc).__name__}.",
                "recovery_hint": "Please verify stairway_id is a valid string and try again.",
            }


def get_nearby_transit_and_cafes(stairway_id: str) -> dict[str, Any]:
    """Looks up public transit lines and nearby coffee or bakery stops for a stairway.

    Use this tool to help tourists reach the base or top of a stairway via Muni
    or cable car and suggest nearby refreshment stops.

    Args:
        stairway_id: Canonical hyphenated stairway ID (e.g., "lyon-street-steps").

    Returns:
        A dictionary containing:
            - status: "success" or "error".
            - stairway_id: Canonical stairway ID.
            - name: Stairway display name.
            - start_address: Nearest cross-street address.
            - nearby_transit: List of Muni/streetcar/cable-car connections.
            - nearby_cafes: List of nearby neighborhood cafes and bakeries.
            - recovery_hint: Guidance if stairway_id is invalid.
    """
    with traced_operation("tool.get_nearby_transit_and_cafes", stairway_id=stairway_id):
        try:
            entry = SF_STAIRWAYS.get(stairway_id.strip().lower())
            if entry is None:
                return {
                    "status": "error",
                    "error_code": "STAIRWAY_NOT_FOUND",
                    "error_message": f"No transit data found for stairway_id '{stairway_id}'.",
                    "recovery_hint": (
                        "Call search_sf_stairway_walks to obtain a valid stairway_id "
                        "before requesting transit and cafe recommendations."
                    ),
                }

            return {
                "status": "success",
                "stairway_id": entry["stairway_id"],
                "name": entry["name"],
                "start_address": entry["start_address"],
                "nearby_transit": entry["nearby_transit"],
                "nearby_cafes": entry["nearby_cafes"],
            }
        except Exception as exc:
            return {
                "status": "error",
                "error_code": "TRANSIT_LOOKUP_FAILED",
                "error_message": f"Transit lookup failed: {type(exc).__name__}.",
                "recovery_hint": "Please retry with a valid canonical stairway_id.",
            }
