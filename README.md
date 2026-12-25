<img src="assets/banner.svg" alt="Learn Google Cloud by building. A path of 12 lessons, from Beginner to Intermediate to Advanced. Just tell your agent: Teach me lesson 1." width="100%">

**Bring the coding agent you already use. Leave with apps running on Google Cloud, and an agent
that knows how to build the next one.**

Works with Antigravity, Claude Code, Codex, Cursor and
[others](NOTES.md#where-the-plugin-works).

## Start in three steps

1. Get the files:

   ```bash
   git clone https://github.com/dattani-harsh/google-cloud-agents.git
   ```

2. Open the folder in your coding agent.
3. Paste this:

   ```text
   Set me up for Google Cloud. I want to learn lesson 1.
   ```

That's it. Your agent installs what is missing, including Google's
[developer plugin](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer).
You need a Google account and a Google Cloud project with billing on. If you don't have a
project, your agent helps you create one.

**Have your own idea?** Skip the lessons and paste this instead:

```text
Set me up for Google Cloud. I want to build my own idea: [describe it in a sentence or two].
Suggest the smallest version we can deploy today, and teach me as we go.
```

## What a lesson feels like

> **You:** I want to learn lesson 1.
>
> **Agent:** We'll put a web page online with Cloud Run. It runs your code only when someone
> visits, so an idle page costs almost nothing. Here is the command, and what it could cost.
> Shall I run it?
>
> **You:** Yes.
>
> **Agent:** It's running, and private to you. Open `http://localhost:8080` to see it through a
> secure connection. Now a question: why did we cap it at three copies?

- **It explains before it acts,** then shows you the real result.
- **It asks first** before it changes permissions, deletes anything or touches billing.
- **It remembers.** Your progress is saved in `PROGRESS.md`, so you continue where you stopped.
- **It cleans up,** so you don't pay for things you forgot.

## Pick a track

| You are | Your agent becomes | Track | Say this to start |
| :--- | :--- | :--- | :--- |
| **New to Google Cloud** | A patient teacher that explains every step in plain words | [Beginner: Build your first apps](#beginner-build-your-first-apps) | *"I want to learn lesson 1."* |
| **An app developer adding AI** | An AI pair programmer that shows how agents, tools and Gemini work | [Intermediate: Add AI](#intermediate-add-ai) | *"I want to learn lesson 7."* |
| **Running a live app** | A cloud engineer that helps you ship safely, watch your app and control cost | [Advanced: Run in production](#advanced-run-in-production) | *"I want to learn lesson 10."* |

**Go one lesson at a time.** Each lesson builds on the last, for you and for your agent. When you
finish one, your agent marks it done, shows how far you've come and sets up the next:

> **Agent:** Lesson 1 done. That's 1 of 12, and your first app is live. Next is lesson 2, where
> your page learns to accept photos. Ready, or save it for tomorrow?

Already know the basics? Start at the level that fits you.

### Beginner: Build your first apps

For developers new to Google Cloud. **Based on the
[workshop](https://github.com/rominirani/google-cloud-developer-plugin-workshop) by
[Romin Irani](https://github.com/rominirani). Thank you, Romin!**

| # | You build | You learn |
| :--- | :--- | :--- |
| 1 | A one-page website | Cloud Run, logs |
| 2 | A photo and receipt upload page | Cloud Storage, service accounts |
| 3 | A tea-shop ordering system | Pub/Sub, Firestore, alerts |
| 4 | A customer review sorter | Gemini, BigQuery |
| 5 | A security check of your own app | Permissions, public access, keys |
| 6 | A design for a ticket-booking platform (nothing is deployed) | Cost, reliability, security |

### Intermediate: Add AI

For developers adding AI to their apps.

| # | You build | You learn |
| :--- | :--- | :--- |
| 7 | An AI assistant that looks up and places orders | Agent Development Kit, tools, asking before acting |
| 8 | A chatbot that answers from your documents | Embeddings, search, showing sources |
| 9 | A voice assistant you can interrupt | Gemini Live API, streaming sound |

### Advanced: Run in production

For developers and teams with live apps.

| # | You build | You learn |
| :--- | :--- | :--- |
| 10 | A push to GitHub that tests and deploys your app | Cloud Build, safe releases, undo |
| 11 | Alerts that tell you before your users do | Cloud Monitoring, uptime checks |
| 12 | A smaller cloud bill | Billing reports, budgets, cleanup |

## Take it home

Say *"I want this setup in all my projects."* Your agent keeps the same habits everywhere:
current Google docs, no secret keys in your code, private by default, and a limit on cost.

---

Found a problem or have a lesson idea?
[Open an issue](https://github.com/dattani-harsh/google-cloud-agents/issues). Setup details and
changes from the workshop are in [NOTES.md](NOTES.md). Licensed under [Apache 2.0](LICENSE).
