# Voice assistant

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** a web page the user talks to, which answers out loud.
**Skills:** `gemini-live-api`, `gemini-api`, `google-cloud-recipe-auth`, `cloud-run-basics`,
`gcloud`

**Lesson example:** a tea-shop assistant that answers short spoken questions.

## How it works

The browser sends microphone sound to your server over a WebSocket, a connection that stays
open both ways. The server passes it to Gemini's Live API and sends the spoken reply back. The
browser never gets a Google credential.

## Build

1. Start from [examples/voice-assistant](../examples/voice-assistant): `main.py`, the page, the
   microphone code, a Dockerfile and tests. Walk through it with the user, then change the instruction.
2. Keep these details, which are easy to get wrong:
   - Sound goes in as 16 kHz, 16-bit mono PCM and comes back at 24 kHz.
   - `session.receive()` ends after each turn, so it is called in a loop.
   - On `interrupted`, the page stops playing at once, so the user can talk over it.
   - The server checks `Origin` and refuses other websites with a 403 before the connection opens.
   - Each conversation ends after five minutes, which limits cost.
3. Take the model from the current `gemini-api` skill. The Live model needs a region such as
   `us-central1`, **not** `global`. The sample reads it from `LIVE_LOCATION`.
4. Install `requirements-dev.txt` and run `python -m pytest`. The tests use a stand-in for Gemini.
   Keep `uvicorn[standard]`, because plain `uvicorn` has no WebSocket support.
5. APIs (ask first): `run`, `aiplatform`, `cloudbuild`, `artifactregistry`, `iam`.
6. Create one service account with `roles/aiplatform.user` on the project (ask first).
7. Deploy privately with `--timeout=600`, `--max=1` and `--concurrency=10`. Set
   `GOOGLE_CLOUD_PROJECT`, and set `ALLOWED_ORIGIN=http://localhost:8080` so the page works
   through the proxy below. Cloud Run counts an
   open WebSocket as a running request, so it charges for the whole conversation, on top of
   Gemini's audio price. Look up both before the user approves.

## Verify

Browsers allow the microphone only on `https` or `localhost`. Run it locally first, then open
the private service with `gcloud run services proxy --port=8080`. The user has to do the talking:

1. Ask a question. The reply is spoken, and both sides appear as text.
2. Ask a second question without reloading.
3. Talk over a long answer. It stops.
4. Press **Stop**. The browser's microphone light goes off.
5. Open the URL signed out: 403.

## If it fails

- **Connection closes at once:** read the server log. It is usually the region or the model ID.
- **403 when connecting:** `Origin` and `Host` differ, for example behind a proxy. Set
  `ALLOWED_ORIGIN` to the exact address in the browser. Do not remove the check.
- **"Set GOOGLE_CLOUD_PROJECT" in the log:** the project ID is missing from the environment.
- **It answers itself:** use headphones, and keep `echoCancellation` on.
- **Fast or slow voice:** the playback rate is not 24 kHz.
- **403 "requires an eligible paid billing account":** not a missing role. In our tests on
  25 December 2026, `gemini-helium` returned this for about half of the calls, while
  `gemini-3.8-flash` and `gemini-embedding-2` always worked on the same project. Repeat the call a
  few times. If only one model fails, tell the user and offer another current model. If every
  model fails, ask them to check that the billing account is a paid one, or to contact Google
  Cloud Billing support.
