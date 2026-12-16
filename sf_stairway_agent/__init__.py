"""San Francisco Stairway Walks Concierge Agent package."""

from __future__ import annotations

__all__ = ["app", "root_agent"]


def __getattr__(name: str):
    if name in ("app", "root_agent"):
        from sf_stairway_agent import agent as _agent

        return getattr(_agent, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
