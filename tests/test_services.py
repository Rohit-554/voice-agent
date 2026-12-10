import os

import onnxruntime
import pytest

from voice_agent.services import select_kokoro_provider

GPU = ["TensorrtExecutionProvider", "CUDAExecutionProvider", "CPUExecutionProvider"]
CPU = ["CPUExecutionProvider"]


@pytest.fixture(autouse=True)
def no_dll_loading(monkeypatch):
    monkeypatch.setattr(onnxruntime, "preload_dlls", lambda: None, raising=False)
    monkeypatch.delenv("ONNX_PROVIDER", raising=False)


@pytest.mark.parametrize(
    "device, available, expected",
    [
        ("auto", GPU, "CUDAExecutionProvider"),
        ("auto", CPU, "CPUExecutionProvider"),
        ("cuda", GPU, "CUDAExecutionProvider"),
        ("cuda", CPU, "CPUExecutionProvider"),
        ("cpu", GPU, "CPUExecutionProvider"),
    ],
)
def test_provider_selection_sets_onnx_provider(device, available, expected):
    assert select_kokoro_provider(device, available) == expected
    assert os.environ["ONNX_PROVIDER"] == expected
