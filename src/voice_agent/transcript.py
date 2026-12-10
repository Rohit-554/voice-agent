"""Collects a session's turns and tool calls and writes them to a local JSON file."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from loguru import logger


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


class Transcript:
    def __init__(self, directory: Path):
        self._directory = directory
        self._started_at = datetime.now(UTC)
        self.entries: list[dict[str, Any]] = []
        self._announced = False

    def add_turn(
        self, role: str, text: str | None, timestamp: str | None = None, interrupted=False
    ):
        if not text or not text.strip():
            return
        entry = {"role": role, "text": text.strip(), "timestamp": timestamp or _now()}
        if interrupted:
            entry["interrupted"] = True
        self.entries.append(entry)
        self.save()

    def add_tool_call(self, name: str, arguments: dict[str, Any]):
        self.entries.append(
            {"role": "tool_call", "name": name, "arguments": arguments, "timestamp": _now()}
        )
        self.save()

    def save(self) -> Path | None:
        if not any(e["role"] == "user" for e in self.entries):
            return None
        self._directory.mkdir(parents=True, exist_ok=True)
        path = self._directory / f"{self._started_at.strftime('%Y%m%dT%H%M%S%fZ')}.json"
        data = {
            "started_at": self._started_at.isoformat(timespec="seconds"),
            "updated_at": _now(),
            "entries": self.entries,
        }
        # Rewritten after every entry so a session that never disconnects still leaves a file.
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        if not self._announced:
            logger.info(f"Transcript: {path}")
            self._announced = True
        return path

    def attach(self, user_aggregator, assistant_aggregator, llms):
        @user_aggregator.event_handler("on_user_turn_stopped")
        async def on_user_turn_stopped(_aggregator, _strategy, message):
            self.add_turn("user", message.content, message.timestamp)

        @assistant_aggregator.event_handler("on_assistant_turn_stopped")
        async def on_assistant_turn_stopped(_aggregator, message):
            self.add_turn("assistant", message.content, message.timestamp, message.interrupted)

        async def on_function_calls_started(_service, function_calls):
            for call in function_calls:
                self.add_tool_call(call.function_name, dict(call.arguments or {}))

        for llm in llms:
            llm.add_event_handler("on_function_calls_started", on_function_calls_started)
