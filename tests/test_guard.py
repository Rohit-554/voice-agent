from pipecat.frames.frames import LLMFullResponseEndFrame, LLMFullResponseStartFrame, LLMTextFrame
from pipecat.tests.utils import run_test

from voice_agent.guard import StopAfterQuestion


def texts(frames):
    return "".join(f.text for f in frames if isinstance(f, LLMTextFrame))


async def run(*chunks):
    frames = [
        LLMFullResponseStartFrame(),
        *(LLMTextFrame(c) for c in chunks),
        LLMFullResponseEndFrame(),
    ]
    down, _ = await run_test(StopAfterQuestion(), frames_to_send=frames, expected_down_frames=None)
    return texts(down)


async def test_drops_everything_after_the_first_question():
    spoken = await run("May I have the name?", " Okay, go on.", " Yes.")
    assert spoken == "May I have the name?"


async def test_cuts_inside_a_chunk():
    assert await run("Which time? Three PM.") == "Which time?"


async def test_keeps_replies_without_questions():
    assert await run("We are open ", "until five.") == "We are open until five."


async def test_resets_for_each_reply():
    frames = [
        LLMFullResponseStartFrame(),
        LLMTextFrame("One? Two."),
        LLMFullResponseEndFrame(),
        LLMFullResponseStartFrame(),
        LLMTextFrame("Three? Four."),
        LLMFullResponseEndFrame(),
    ]
    down, _ = await run_test(StopAfterQuestion(), frames_to_send=frames, expected_down_frames=None)
    assert texts(down) == "One?Three?"
