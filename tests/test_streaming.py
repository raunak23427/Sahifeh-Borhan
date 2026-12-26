import asyncio
import io
import json
from unittest.mock import patch

import httpx
import pytest
import requests

from sahifeh_borhan.api import app
from sahifeh_borhan.core.providers import ProviderConfig, UniversalLLMClient


def response(text):
    result = requests.Response()
    result.status_code = 200
    result.raw = io.BytesIO(text.encode())
    return result


@pytest.mark.parametrize("provider", ["openai", "custom_openai", "lmstudio", "vllm"])
def test_openai_stream(provider):
    client = UniversalLLMClient(ProviderConfig(provider=provider, api_key="test"))
    stream = response(
        ': keep-alive\r\n\r\n'
        'data: {"choices":[{"delta":{"role":"assistant"}}]}\n\n'
        'data: {"choices":[{"delta":{"content":"سلام"}}]}\n\n'
        'data: {"choices":[{"delta":{"content":" دنیا"}}]}\n\n'
        'data: {"choices":[]}\n\ndata: [DONE]\n\n'
    )
    with patch("requests.post", return_value=stream) as post:
        assert list(client.stream_generate("system", "question")) == ["سلام", " دنیا"]
    assert post.call_args.args[0].endswith("/chat/completions")
    assert post.call_args.kwargs["stream"] and post.call_args.kwargs["json"]["stream"]
    assert stream.raw.closed


def test_ollama_yields_before_completion_and_closes_on_cancel():
    client = UniversalLLMClient(ProviderConfig(provider="ollama"))
    stream = response('{"message":{"content":"first"}}\ninvalid\n')
    with patch("requests.post", return_value=stream):
        chunks = client.stream_generate("system", "question")
        assert next(chunks) == "first"
        chunks.close()
    assert stream.raw.closed


async def request_stream(config, multi_step=False):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        return await client.post("/api/council/stream", json={
            "message": "عدالت", "multi_step": multi_step, "provider_config": config,
        })


def events(config):
    res = asyncio.run(request_stream(config))
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("text/event-stream")
    return [json.loads(line[6:]) for line in res.text.splitlines() if line.startswith("data: ")]


def test_council_stream_ollama(monkeypatch):
    monkeypatch.setenv("SAHIFEH_PROVIDER", "offline")
    monkeypatch.delenv("SAHIFEH_BASE_URL", raising=False)
    monkeypatch.delenv("SAHIFEH_MODEL", raising=False)
    stream = response(
        '{"message":{"content":"one\\ntwo"}}\n'
        '{"message":{"content":"!"},"done":true}\n'
    )
    with patch("requests.post", return_value=stream) as post:
        assert events({"provider": "ollama"}) == [
            {"delta": "one\ntwo"}, {"delta": "!"}, {"done": True},
        ]
    assert post.call_count == 1
    defaults = ProviderConfig(provider="ollama").resolved()
    assert post.call_args.args[0] == defaults.base_url + "/api/chat"
    assert post.call_args.kwargs["json"]["model"] == defaults.model


def test_stream_does_not_forward_server_key_to_override(monkeypatch):
    monkeypatch.setenv("SAHIFEH_API_KEY", "test-only")
    with patch("requests.post") as post:
        res = asyncio.run(request_stream({"provider": "custom", "base_url": "https://example.invalid"}))
    assert res.status_code == 400
    post.assert_not_called()


def test_non_streaming_provider_returns_one_chunk():
    with patch.object(UniversalLLMClient, "complete", return_value="full answer") as complete:
        assert events({"provider": "gemini"}) == [{"delta": "full answer"}, {"done": True}]
    complete.assert_called_once()


def test_interrupted_stream_has_no_success_event():
    with patch("requests.post", return_value=response('{"message":{"content":"partial"}}\n')):
        assert events({"provider": "ollama"}) == [
            {"delta": "partial"}, {"error": "Provider stream failed"},
        ]


def test_offline_fallback():
    with patch("requests.post") as post:
        answer, end = events({"provider": "offline"})
    assert answer["delta"] and end == {"done": True}
    post.assert_not_called()


def test_only_synthesis_is_streamed():
    with patch.object(UniversalLLMClient, "complete", return_value="specialist") as complete, \
         patch.object(UniversalLLMClient, "stream_generate", return_value=iter(["final"])) as stream:
        res = asyncio.run(request_stream({"provider": "ollama"}, multi_step=True))
    assert complete.called
    stream.assert_called_once()
    assert "specialist" in stream.call_args.args[1]
    assert "specialist" not in res.text
    assert json.loads(res.text.splitlines()[0][6:]) == {"delta": "final"}


def test_openai_error_after_delta():
    stream = response(
        'data: {"choices":[{"delta":{"content":"start"}}]}\n\n'
        'data: {"error":{"message":"private detail"}}\n\n'
    )
    with patch("requests.post", return_value=stream):
        assert events({"provider": "custom_openai"}) == [
            {"delta": "start"}, {"error": "Provider stream failed"},
        ]
    assert stream.raw.closed


@pytest.mark.parametrize("body", ['{"error":"private detail"}\n', 'invalid\n', ''])
def test_stream_failure_is_not_reported_as_success(body):
    with patch("requests.post", return_value=response(body)):
        assert events({"provider": "ollama"}) == [{"error": "Provider stream failed"}]
