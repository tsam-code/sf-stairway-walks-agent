"""Automated ADK evaluation harness against the SF Stairway Walks golden dataset."""

from __future__ import annotations

import pathlib

import pytest

EVAL_DATA_DIR = pathlib.Path(__file__).parent / "eval_data"
GOLDEN_EVALSET = EVAL_DATA_DIR / "golden.evalset.json"
EVAL_CONFIG = EVAL_DATA_DIR / "test_config.json"


@pytest.mark.asyncio
async def test_sf_stairway_agent_golden_evalset() -> None:
    """Runs ADK AgentEvaluator against golden multi-turn stairway scenarios."""
    from google.adk.evaluation.agent_evaluator import AgentEvaluator

    await AgentEvaluator.evaluate(
        agent_module="sf_stairway_agent",
        eval_dataset_file_path_or_dir=str(GOLDEN_EVALSET),
        num_runs=1,
    )
