"""Curated synthetic catalog of iconic San Francisco public stairway walks."""

from __future__ import annotations

from typing import Any

SF_STAIRWAYS: dict[str, dict[str, Any]] = {
    "16th-avenue-tiled-steps": {
        "stairway_id": "16th-avenue-tiled-steps",
        "name": "16th Avenue Tiled Steps",
        "neighborhood": "Golden Gate Heights",
        "step_count": 163,
        "elevation_gain_feet": 115,
        "difficulty": "moderate",
        "features": ["mosaic_tile_art", "panoramic_views", "lush_gardens", "sunset_spot"],
        "start_address": "16th Ave & Moraga St, San Francisco, CA",
        "highlights": (
            "World-famous sea-to-stars handmade ceramic mosaic covering 163 steps, "
            "framed by native California succulent gardens; continue uphill to Grandview Park."
        ),
        "handrails": True,
        "surface": "concrete_with_mosaic_risers",
        "steep_grade_pct": 22,
        "nearby_transit": ["Muni N-Judah (19th Ave & Judah St)", "Muni 28 Bus"],
        "nearby_cafes": ["Arizmendi Bakery (9th Ave)", "Snowbird Coffee (9th Ave)"],
        "microclimate_zone": "westside_fog_belt",
    },
    "hidden-garden-steps": {
        "stairway_id": "hidden-garden-steps",
        "name": "Hidden Garden Steps",
        "neighborhood": "Inner Sunset",
        "step_count": 148,
        "elevation_gain_feet": 100,
        "difficulty": "easy",
        "features": ["mosaic_tile_art", "lush_gardens", "family_friendly"],
        "start_address": "16th Ave between Kirkham St & Lawton St, San Francisco, CA",
        "highlights": (
            "Vibrant botanical mosaic stairway just two blocks north of the 16th Avenue "
            "Tiled Steps—quieter, equally artistic, and easy to pair in a single loop."
        ),
        "handrails": True,
        "surface": "concrete_with_mosaic_risers",
        "steep_grade_pct": 18,
        "nearby_transit": ["Muni N-Judah (16th Ave & Judah St)", "Muni 7 Bus"],
        "nearby_cafes": ["Tartine Inner Sunset (9th Ave)", "Andytown Coffee Roasters"],
        "microclimate_zone": "westside_fog_belt",
    },
    "filbert-street-steps": {
        "stairway_id": "filbert-street-steps",
        "name": "Filbert Street Steps",
        "neighborhood": "Telegraph Hill",
        "step_count": 377,
        "elevation_gain_feet": 230,
        "difficulty": "challenging",
        "features": [
            "lush_gardens",
            "wild_parrots",
            "historic_architecture",
            "panoramic_views",
        ],
        "start_address": "Sansome St & Filbert St (climb toward Coit Tower), San Francisco, CA",
        "highlights": (
            "Historic wooden and concrete walkways winding past 19th-century cottages, "
            "Grace Marchant's terraced gardens, and flocks of wild Telegraph Hill parrots."
        ),
        "handrails": True,
        "surface": "wooden_planks_and_concrete",
        "steep_grade_pct": 31,
        "nearby_transit": ["F-Market Historic Streetcar (Embarcadero)", "Muni 39 Coit Bus"],
        "nearby_cafes": ["Caffe Trieste (North Beach)", "Blue Bottle Ferry Building"],
        "microclimate_zone": "bayside_sunny",
    },
    "greenwich-street-steps": {
        "stairway_id": "greenwich-street-steps",
        "name": "Greenwich Street Steps",
        "neighborhood": "Telegraph Hill",
        "step_count": 320,
        "elevation_gain_feet": 215,
        "difficulty": "challenging",
        "features": ["lush_gardens", "wild_parrots", "panoramic_views", "historic_architecture"],
        "start_address": "Battery St & Greenwich St, San Francisco, CA",
        "highlights": (
            "Parallel sister stairway to Filbert Steps featuring dramatic Bay Bridge views, "
            "Art Deco Julius' Castle, and quiet shaded terraces."
        ),
        "handrails": True,
        "surface": "concrete_and_brick",
        "steep_grade_pct": 29,
        "nearby_transit": ["F-Market Historic Streetcar", "Muni 39 Coit Bus"],
        "nearby_cafes": ["Mario's Bohemian Cigar Store Cafe", "Reveille Coffee Co."],
        "microclimate_zone": "bayside_sunny",
    },
    "lyon-street-steps": {
        "stairway_id": "lyon-street-steps",
        "name": "Lyon Street Steps",
        "neighborhood": "Pacific Heights",
        "step_count": 332,
        "elevation_gain_feet": 225,
        "difficulty": "challenging",
        "features": ["panoramic_views", "lush_gardens", "historic_architecture", "sunset_spot"],
        "start_address": "Broadway & Lyon St descending to Green St / Presidio, San Francisco, CA",
        "highlights": (
            "Grand Beaux-Arts stone staircase bordering the Presidio with sweeping vistas "
            "of the Palace of Fine Arts, Marina, and Marin Headlands."
        ),
        "handrails": True,
        "surface": "stone_and_concrete",
        "steep_grade_pct": 27,
        "nearby_transit": ["Muni 43 Masonic Bus", "Muni 45 Union/Stockton Bus"],
        "nearby_cafes": ["Wrecking Ball Coffee Roasters (Union St)", "b. patisserie (California St)"],
        "microclimate_zone": "presidio_breezy",
    },
    "vulcan-stairway": {
        "stairway_id": "vulcan-stairway",
        "name": "Vulcan Stairway",
        "neighborhood": "Corona Heights",
        "step_count": 140,
        "elevation_gain_feet": 95,
        "difficulty": "easy",
        "features": ["lush_gardens", "historic_architecture", "family_friendly"],
        "start_address": "Levant St & Ord St, San Francisco, CA",
        "highlights": (
            "Storybook pedestrian-only garden lane lined with craftsman cottages, ferns, "
            "and blooming jasmine tucked above the Castro."
        ),
        "handrails": True,
        "surface": "concrete_and_flagstone",
        "steep_grade_pct": 16,
        "nearby_transit": ["Muni K/M/T Metro (Castro Station)", "Muni 33 Ashbury Bus"],
        "nearby_cafes": ["Philz Coffee (Castro)", "Spike's Coffees & Teas"],
        "microclimate_zone": "central_sheltered",
    },
    "saturn-street-steps": {
        "stairway_id": "saturn-street-steps",
        "name": "Saturn Street Steps",
        "neighborhood": "Corona Heights",
        "step_count": 175,
        "elevation_gain_feet": 130,
        "difficulty": "moderate",
        "features": ["lush_gardens", "panoramic_views", "sunset_spot"],
        "start_address": "Ord St & Saturn St, San Francisco, CA",
        "highlights": (
            "Scenic climb linking the Castro to Corona Heights Park, famous for a small "
            "neighborhood garden oasis and views across the downtown skyline."
        ),
        "handrails": True,
        "surface": "concrete",
        "steep_grade_pct": 23,
        "nearby_transit": ["Muni Metro Castro Station", "Muni 37 Corbett Bus"],
        "nearby_cafes": ["Reveille Coffee (Castro)", "Castro Coffee Company"],
        "microclimate_zone": "central_sheltered",
    },
    "esmeralda-slide-steps": {
        "stairway_id": "esmeralda-slide-steps",
        "name": "Esmeralda Avenue & Seward-Style Slide Steps",
        "neighborhood": "Bernal Heights",
        "step_count": 156,
        "elevation_gain_feet": 120,
        "difficulty": "moderate",
        "features": ["panoramic_views", "family_friendly", "lush_gardens"],
        "start_address": "Coleridge St & Esmeralda Ave, San Francisco, CA",
        "highlights": (
            "Playful neighborhood stairway on Bernal Hill featuring dual metal slides "
            "built right alongside the steps and sweeping southern skyline views."
        ),
        "handrails": True,
        "surface": "concrete",
        "steep_grade_pct": 21,
        "nearby_transit": ["Muni 24 Divisadero Bus", "Muni 67 Bernal Heights Bus"],
        "nearby_cafes": ["Pinhole Coffee (Cortland Ave)", "Martha & Bros Coffee"],
        "microclimate_zone": "bayside_sunny",
    },
    "macondray-lane-steps": {
        "stairway_id": "macondray-lane-steps",
        "name": "Macondray Lane & Taylor Street Steps",
        "neighborhood": "Russian Hill",
        "step_count": 110,
        "elevation_gain_feet": 80,
        "difficulty": "easy",
        "features": ["lush_gardens", "historic_architecture", "family_friendly"],
        "start_address": "Jones St & Macondray Ln descending to Taylor St, San Francisco, CA",
        "highlights": (
            "Cobblestone secret garden lane that inspired Armistead Maupin's 'Tales of the City', "
            "ending in a shaded wooden staircase looking toward the Bay."
        ),
        "handrails": True,
        "surface": "cobblestone_and_wood",
        "steep_grade_pct": 15,
        "nearby_transit": ["Powell-Hyde Cable Car", "Muni 41 Union Bus"],
        "nearby_cafes": ["Saint Frank Coffee (Polk St)", "Caffe Greco (North Beach)"],
        "microclimate_zone": "bayside_sunny",
    },
    "vermont-street-mckinley-steps": {
        "stairway_id": "vermont-street-mckinley-steps",
        "name": "McKinley Square & 20th Street Steps",
        "neighborhood": "Potrero Hill",
        "step_count": 132,
        "elevation_gain_feet": 105,
        "difficulty": "moderate",
        "features": ["panoramic_views", "sunset_spot", "lush_gardens"],
        "start_address": "20th St & Vermont St, San Francisco, CA",
        "highlights": (
            "Sun-drenched Potrero Hill climb near the famously crooked Vermont Street "
            "with unobstructed views of downtown San Francisco and Mission Bay."
        ),
        "handrails": True,
        "surface": "concrete",
        "steep_grade_pct": 20,
        "nearby_transit": ["Muni 19 Polk Bus", "Caltrain 22nd Street Station"],
        "nearby_cafes": ["Farley's Coffeehouse (18th St)", "Plow (18th St)"],
        "microclimate_zone": "bayside_sunny",
    },
}

MICROCLIMATE_ADVISORIES: dict[str, dict[str, Any]] = {
    "westside_fog_belt": {
        "typical_temp_f": "54-62°F",
        "wind_advisory": "Moderate ocean breeze (12-18 mph); fog common mornings and late afternoons.",
        "footwear_note": "Mosaic risers can be damp with marine mist—wear grippy rubber soles.",
        "best_window": "11:00 AM - 3:30 PM for clear ocean views, or 30 min before sunset on clear days.",
    },
    "bayside_sunny": {
        "typical_temp_f": "60-70°F",
        "wind_advisory": "Light to moderate bay breeze; generally 6-10°F warmer than Ocean Beach.",
        "footwear_note": "Wooden planks on Telegraph Hill can be slick after rain; use handrails.",
        "best_window": "8:30 AM - 11:30 AM for golden light on the Bay Bridge and fewer crowds.",
    },
    "presidio_breezy": {
        "typical_temp_f": "56-64°F",
        "wind_advisory": "Gusty afternoon winds off the Golden Gate channel—bring a windbreaker.",
        "footwear_note": "Steep stone steps; trekking downhill is gentler on the knees if preferred.",
        "best_window": "9:00 AM - 1:00 PM before afternoon Golden Gate gusts pick up.",
    },
    "central_sheltered": {
        "typical_temp_f": "58-68°F",
        "wind_advisory": "Sheltered from coastal fog by Twin Peaks; mild breezes at ridge tops.",
        "footwear_note": "Standard walking sneakers work well; carry water for ridge connectors.",
        "best_window": "Anytime between 9:00 AM and 5:00 PM.",
    },
}
