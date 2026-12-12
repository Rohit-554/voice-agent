"""Pipeline assembly and entry point. Run with `uv run voice-agent`."""

import sys
from datetime import datetime
from importlib.resources import files

from dotenv import load_dotenv
from loguru import logger
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import LLMRunFrame, TTSSpeakFrame
from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver
from pipecat.pipeline.llm_switcher import LLMSwitcher
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker, ProcessorUnusablePolicy
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.transports.base_transport import TransportParams
from pipecat.workers.runner import WorkerRunner

from voice_agent.config import ConfigError, Settings, load_settings
from voice_agent.failover import FailoverOnLimits, enable_failover
from voice_agent.guard import StopAfterQuestion
from voice_agent.language import profile
from voice_agent.services import build_llms, build_stt, build_tts
from voice_agent.tools.appointments import AppointmentStore, make_tools
from voice_agent.transcript import Transcript

TRANSPORT_PARAMS = {
    "webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True),
}


def system_prompt(settings: Settings, now: datetime | None = None) -> str:
    prompts = files("voice_agent.prompts")
    template = prompts.joinpath("system.md").read_text(encoding="utf-8")
    addendum = profile(settings.agent_language, settings.clinic_name).prompt_addendum
    if addendum:
        template += "\n" + prompts.joinpath(addendum).read_text(encoding="utf-8")
    now = now or datetime.now()
    clock = now.strftime("%I:%M %p").lstrip("0")
    return template.format(
        clinic_name=settings.clinic_name,
        now=f"{now.strftime('%A, %d %B %Y (%Y-%m-%d)')}, {clock}",
    )


def build_aggregators(context: LLMContext) -> LLMContextAggregatorPair:
    # VAD is off unless passed here, and Groq Whisper only transcribes VAD-marked speech.
    # Turn ends are then decided by Pipecat's default local smart-turn v3 model.
    return LLMContextAggregatorPair(
        context, user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer())
    )


async def bot(runner_args: RunnerArguments):
    settings = load_settings()
    transport = await create_transport(runner_args, TRANSPORT_PARAMS)

    lang = profile(settings.agent_language, settings.clinic_name)
    store = AppointmentStore(settings.db_path)
    context = LLMContext(tools=make_tools(store, lang.spoken_time))
    user_aggregator, assistant_aggregator = build_aggregators(context)

    stt = build_stt(settings)
    llms = build_llms(settings, system_prompt(settings))
    llm = LLMSwitcher(llms=llms, strategy_type=FailoverOnLimits) if len(llms) > 1 else llms[0]
    logger.info(f"LLMs: {' then '.join(service.name for service in llms)}")
    tts = build_tts(settings)

    async def say_holding_line(_service, _function_calls):
        await tts.queue_frame(TTSSpeakFrame(lang.holding_line))

    for service in llms:
        service.add_event_handler("on_function_calls_started", say_holding_line)

    transcript = Transcript(settings.transcripts_dir)
    transcript.attach(user_aggregator, assistant_aggregator, llms)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            user_aggregator,
            llm,
            StopAfterQuestion(),
            tts,
            transport.output(),
            assistant_aggregator,
        ]
    )

    latency = UserBotLatencyObserver()

    @latency.event_handler("on_latency_measured")
    async def on_latency_measured(_observer, seconds: float):
        logger.info(f"Response latency: {seconds * 1000:.0f} ms")

    worker = PipelineWorker(
        pipeline,
        params=PipelineParams(enable_metrics=True, enable_usage_metrics=True),
        observers=[latency],
        idle_timeout_secs=runner_args.pipeline_idle_timeout_secs,
        # With a backup LLM, a dead primary should fail over instead of ending the call.
        processor_unusable_policy=(
            ProcessorUnusablePolicy.CONTINUE if len(llms) > 1 else ProcessorUnusablePolicy.END
        ),
    )
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    if isinstance(llm, LLMSwitcher):
        enable_failover(llm, worker)

    @transport.event_handler("on_client_connected")
    async def on_client_connected(_transport, _client):
        logger.info("Client connected")
        context.add_message(
            {"role": "developer", "content": "Greet the caller and say you can book appointments."}
        )
        await worker.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(_transport, _client):
        logger.info("Client disconnected")
        transcript.save()
        await runner.cancel()

    await runner.run()


def main():
    # Pipecat's banner uses box-drawing characters that crash cp1252 consoles on Windows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv(override=True)
    try:
        load_settings()
    except ConfigError as e:
        logger.error(str(e))
        sys.exit(1)

    from pipecat.runner.run import main as run_main

    # Pipecat's runner looks for `bot` on __main__, which is the console-script shim here.
    sys.modules["__main__"].bot = bot
    if "-t" not in sys.argv and "--transport" not in sys.argv:
        sys.argv += ["-t", "webrtc"]
    run_main()


if __name__ == "__main__":
    main()
