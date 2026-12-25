import asyncio
import contextlib
import json

import pytest
from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient
from google.genai import types

import main


class Gemini:
    """Stands in for a Live API session: each sound it hears gets one reply."""

    def __init__(self):
        self.heard, self.ready = [], asyncio.Queue()

    async def send_realtime_input(self, audio):
        self.heard.append(audio)
        self.ready.put_nowait(1)

    async def receive(self):
        await self.ready.get()
        sound = types.Part(inline_data=types.Blob(data=b"\1\2", mime_type="audio/pcm"))
        for content in (
            types.LiveServerContent(input_transcription=types.Transcription(text="hi")),
            types.LiveServerContent(model_turn=types.Content(parts=[sound])),
            types.LiveServerContent(interrupted=True),
        ):
            yield types.LiveServerMessage(server_content=content)


class Browser:
    """Stands in for the page: speaks twice, then leaves."""

    def __init__(self, origin="https://shop.example"):
        self.headers = {"origin": origin, "host": "shop.example"}
        self.sent, self.accepted, self.closed, self.turns = [], False, None, 2

    async def accept(self): self.accepted = True
    async def close(self, code=1000): self.closed = code
    async def send_text(self, text): self.sent.append(json.loads(text))
    async def send_bytes(self, data): self.sent.append(data)

    async def receive_bytes(self):
        await asyncio.sleep(0.02)
        if not self.turns:
            raise WebSocketDisconnect()
        self.turns -= 1
        return b"\0\0" * 1600


def talk(monkeypatch, browser, error=None):
    gemini = []

    @contextlib.asynccontextmanager
    async def connect():
        if error:
            raise error
        gemini.append(Gemini())
        yield gemini[0]

    monkeypatch.setattr(main, "connect", connect)
    asyncio.run(main.talk(browser))
    return gemini


def test_two_turns(monkeypatch):
    browser = Browser()
    gemini = talk(monkeypatch, browser)
    turn = [{"type": "text", "who": "you", "text": "hi"}, b"\1\2", {"type": "interrupted"}]
    assert browser.sent == turn * 2
    assert gemini[0].heard[0].mime_type == "audio/pcm;rate=16000"


def test_other_websites_are_refused(monkeypatch):
    browser = Browser(origin="https://evil.example")
    assert talk(monkeypatch, browser) == [] and browser.closed and not browser.accepted


def test_one_extra_address_can_be_allowed(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGIN", "http://localhost:8080")
    assert talk(monkeypatch, Browser(origin="http://localhost:8080"))
    assert talk(monkeypatch, Browser(origin="http://localhost:9999")) == []


def test_missing_project_is_explained(monkeypatch):
    monkeypatch.delenv("GOOGLE_CLOUD_PROJECT", raising=False)
    with pytest.raises(RuntimeError, match="Set GOOGLE_CLOUD_PROJECT"):
        main.connect()


def test_failure_is_logged_not_shown(monkeypatch, capsys):
    browser = Browser()
    talk(monkeypatch, browser, RuntimeError("no access"))
    assert browser.sent == [{"type": "ended"}] and "no access" in capsys.readouterr().out


def test_pages():
    client = TestClient(main.app)
    assert [client.get(p).status_code for p in ("/", "/static/mic.js", "/health")] == [200] * 3
