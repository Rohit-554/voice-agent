import pytest
from pipecat.frames.frames import ErrorFrame
from pipecat.utils.errors import ErrorCategory

from voice_agent.failover import FailoverOnLimits


class FakeLLM:
    def __init__(self, name, usable=True):
        self.name = name
        self.is_usable = usable

    async def queue_frame(self, *_args, **_kwargs):
        pass


@pytest.fixture
def services():
    return FakeLLM("groq"), FakeLLM("gemini")


def error(processor, category):
    return ErrorFrame(error="boom", processor=processor, category=category)


@pytest.mark.parametrize(
    "category",
    [
        ErrorCategory.RATE_LIMIT,
        ErrorCategory.QUOTA,
        ErrorCategory.SERVER,
        ErrorCategory.CONNECTIVITY,
    ],
)
async def test_switches_on_free_tier_and_outage_errors(services, category):
    groq, gemini = services
    strategy = FailoverOnLimits(list(services))
    assert await strategy.handle_error(error(groq, category)) is gemini
    assert strategy.active_service is gemini


async def test_switches_when_service_became_unusable(services):
    groq, gemini = services
    groq.is_usable = False
    strategy = FailoverOnLimits(list(services))
    assert await strategy.handle_error(error(groq, ErrorCategory.AUTHENTICATION)) is gemini


async def test_ignores_minor_errors(services):
    groq, _ = services
    strategy = FailoverOnLimits(list(services))
    assert await strategy.handle_error(error(groq, ErrorCategory.APPLICATION)) is None
    assert strategy.active_service is groq


async def test_no_switch_when_backup_unusable(services):
    groq, gemini = services
    gemini.is_usable = False
    strategy = FailoverOnLimits(list(services))
    assert await strategy.handle_error(error(groq, ErrorCategory.RATE_LIMIT)) is None
