"""Switch to the backup LLM when the active one hits free-tier limits or goes down."""

import asyncio

from loguru import logger
from pipecat.frames.frames import ErrorFrame, LLMRunFrame, ManuallySwitchServiceFrame
from pipecat.pipeline.llm_switcher import LLMSwitcher
from pipecat.pipeline.service_switcher import ServiceSwitcherStrategyManual
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.utils.errors import ErrorCategory

# Pipecat only fails over on permanent errors; free tiers mostly fail with these.
SWITCH_ON = frozenset(
    {
        ErrorCategory.RATE_LIMIT,
        ErrorCategory.QUOTA,
        ErrorCategory.SERVER,
        ErrorCategory.CONNECTIVITY,
    }
)

COOLDOWN_SECS = 60


class FailoverOnLimits(ServiceSwitcherStrategyManual):
    async def handle_error(self, error: ErrorFrame) -> FrameProcessor | None:
        failed = error.processor or self._active_service
        if failed is not self._active_service:
            return None
        if failed.is_usable and error.category not in SWITCH_ON:
            return None
        for candidate in self._services:
            if candidate is not failed and candidate.is_usable:
                return await self._set_active_if_available(candidate)
        return None


def enable_failover(switcher: LLMSwitcher, worker, cooldown_secs: float = COOLDOWN_SECS):
    """Retry the failed turn on the backup, then return to the primary after a cool-down."""
    primary = switcher.strategy.services[0]
    # Gemini stores thought signatures in the context; the other LLM skips them and
    # this module logs that as an ERROR on every turn. Its only other log is about
    # image attachments, which this agent never sends.
    logger.disable("pipecat.processors.aggregators.llm_context")
    switch_back: asyncio.Task | None = None

    async def return_to_primary():
        await asyncio.sleep(cooldown_secs)
        await worker.queue_frames([ManuallySwitchServiceFrame(service=primary)])

    @switcher.strategy.event_handler("on_service_switched")
    async def on_service_switched(_strategy, service):
        nonlocal switch_back
        logger.warning(f"LLM switched to {service.name}")
        if service is primary:
            return
        # The failed turn produced no reply, so ask the backup for one.
        await worker.queue_frames([LLMRunFrame()])
        if primary.is_usable and (switch_back is None or switch_back.done()):
            switch_back = asyncio.create_task(return_to_primary())
