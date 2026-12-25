import asyncio
import contextlib
import json
import os
from urllib.parse import urlsplit

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import types

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"))
RULES = "You are a friendly tea shop assistant. Keep every answer to one or two short sentences."


def connect():
    project = os.environ.get("GOOGLE_CLOUD_PROJECT")
    if not project:
        raise RuntimeError("Set GOOGLE_CLOUD_PROJECT to your Google Cloud project ID.")
    client = genai.Client(
        enterprise=True,
        project=project,
        location=os.environ.get("LIVE_LOCATION", "us-central1"),
    )
    config = types.LiveConnectConfig(
        response_modalities=[types.Modality.AUDIO],
        system_instruction=RULES,
        input_audio_transcription=types.AudioTranscriptionConfig(),
        output_audio_transcription=types.AudioTranscriptionConfig(),
    )
    return client.aio.live.connect(model=os.environ.get("LIVE_MODEL", "gemini-3.8-live"), config=config)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def home():
    return FileResponse("static/index.html")


async def listen(ws: WebSocket, session):
    while True:
        chunk = await ws.receive_bytes()
        await session.send_realtime_input(audio=types.Blob(data=chunk, mime_type="audio/pcm;rate=16000"))


async def speak(ws: WebSocket, session):
    while True:  # receive() ends after each turn, so call it again
        async for message in session.receive():
            content = message.server_content
            if not content:
                continue
            if content.interrupted:
                await ws.send_text(json.dumps({"type": "interrupted"}))
            for who, said in (("you", content.input_transcription), ("assistant", content.output_transcription)):
                if said and said.text:
                    await ws.send_text(json.dumps({"type": "text", "who": who, "text": said.text}))
            for part in (content.model_turn.parts or []) if content.model_turn else []:
                if part.inline_data and part.inline_data.data:
                    await ws.send_bytes(part.inline_data.data)


@app.websocket("/talk")
async def talk(ws: WebSocket):
    # Browsers let any website open a WebSocket, so accept only our own page, or the one
    # address in ALLOWED_ORIGIN. Closing before accept() refuses the connection with HTTP 403.
    origin = ws.headers.get("origin", "")
    allowed = os.environ.get("ALLOWED_ORIGIN")
    if urlsplit(origin).netloc != ws.headers.get("host") and (not allowed or origin != allowed):
        return await ws.close()
    await ws.accept()
    try:
        async with asyncio.timeout(300), connect() as session:
            tasks = [asyncio.create_task(listen(ws, session)), asyncio.create_task(speak(ws, session))]
            try:
                done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    task.result()
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
    except WebSocketDisconnect:
        return
    except Exception as error:
        print(json.dumps({"severity": "ERROR", "message": f"voice session ended: {error!r}"}), flush=True)
        with contextlib.suppress(Exception):
            await ws.send_text(json.dumps({"type": "ended"}))
            await ws.close()
