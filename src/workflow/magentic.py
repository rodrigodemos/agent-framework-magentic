"""Magentic workflow assembly using MagenticBuilder."""

import logging

from agent_framework import Workflow
from agent_framework.orchestrations import MagenticBuilder

from src.agents.factory import create_all_agents, create_manager_agent
from src.config import get_workflow_config

logger = logging.getLogger(__name__)


def build_magentic_workflow() -> Workflow:
    """Build the Magentic orchestration workflow from configuration.

    Uses the dual-loop architecture from the Magentic-One paper:
    - Outer loop (Task Ledger): high-level planning, fact gathering, replanning on stalls
    - Inner loop (Progress Ledger): per-step progress tracking, agent selection, stall detection

    The StandardMagenticManager (created via MagenticBuilder) implements both loops.

    Note: intermediate_outputs is forced to False for DevUI compatibility — the
    magentic_orchestrator events contain Message objects that DevUI's mapper cannot
    serialize (GitHub #1310). Only the final synthesized output is surfaced.
    """
    participants = create_all_agents()
    manager = create_manager_agent()
    wf_config = get_workflow_config()

    builder = MagenticBuilder(
        participants=participants,
        manager_agent=manager,
        max_round_count=wf_config.get("max_round_count", 10),
        max_stall_count=wf_config.get("max_stall_count", 3),
        max_reset_count=wf_config.get("max_reset_count", 2),
        # Force intermediate_outputs=False for DevUI: avoids magentic_orchestrator
        # events that cause PydanticSerializationError on Message objects, and
        # prevents verbose internal agent-to-agent chatter from flooding the chat.
        intermediate_outputs=False,
    )

    if wf_config.get("enable_plan_review", False):
        builder = builder.with_plan_review(enable=True)

    return builder.build()
