"""Stop a reply at its first question so the agent waits for the caller.

Some models keep writing past their own question, inventing the caller's
answers and acting on them. Text after the first question mark in a response
is dropped before it reaches speech or the conversation history.
"""

from pipecat.frames.frames import Frame, LLMFullResponseStartFrame, LLMTextFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor


class StopAfterQuestion(FrameProcessor):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._asked = False

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMFullResponseStartFrame):
            self._asked = False
        elif isinstance(frame, LLMTextFrame):
            if self._asked:
                return
            end = frame.text.find("?")
            if end != -1:
                self._asked = True
                frame.text = frame.text[: end + 1]
        await self.push_frame(frame, direction)
