import json
import subprocess

from voice_agent.transcript import Transcript


def test_turns_and_tool_calls_saved_in_order(tmp_path):
    t = Transcript(tmp_path)
    t.add_turn("assistant", "Hello, Sunrise Clinic.")
    t.add_turn("user", "Book me for Monday.")
    t.add_tool_call("list_open_slots", {"date": "2030-01-07"})
    t.add_turn("assistant", "I have nine AM", interrupted=True)

    data = json.loads(t.save().read_text(encoding="utf-8"))
    assert [e["role"] for e in data["entries"]] == ["assistant", "user", "tool_call", "assistant"]
    assert data["entries"][2]["arguments"] == {"date": "2030-01-07"}
    assert data["entries"][3]["interrupted"] is True


def test_empty_text_is_skipped(tmp_path):
    t = Transcript(tmp_path)
    t.add_turn("user", "  ")
    t.add_turn("assistant", None)
    assert t.entries == []


def test_nothing_saved_when_user_never_spoke(tmp_path):
    t = Transcript(tmp_path)
    t.add_turn("assistant", "Hello?")
    assert t.save() is None
    assert list(tmp_path.iterdir()) == []


def test_transcripts_are_git_ignored():
    result = subprocess.run(
        ["git", "check-ignore", "-q", "transcripts/x.json"], capture_output=True
    )
    assert result.returncode == 0


def test_file_written_after_first_user_turn_without_save(tmp_path):
    t = Transcript(tmp_path)
    t.add_turn("assistant", "Hello.")
    assert list(tmp_path.iterdir()) == []
    t.add_turn("user", "Book me in.")
    t.add_tool_call("list_open_slots", {"date": "2030-01-07"})
    (path,) = tmp_path.iterdir()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert [e["role"] for e in data["entries"]] == ["assistant", "user", "tool_call"]
