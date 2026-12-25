# Google Cloud: agent instructions

Follow these rules for any task that touches Google Cloud. If a playbook file is
missing, say so and continue with the rules here.

**If the user wants to learn, names a lesson or brings their own idea, read
[tutorials](playbooks/tutorials.md) before you reply or suggest a design.** It says what to ask
first and how to teach.

## Set up first

At the start of a session, check what is missing. Checking changes nothing, so do it
without asking. Skip what is already in place.

| Check | If it is missing |
| :--- | :--- |
| `gcloud --version` | Install the CLI, see below |
| `google-cloud-developer` in your harness's plugin list | Install the [plugin](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer), see below |
| `gcloud auth list --format=json` shows an active account | Ask the user to run `gcloud auth login` |
| A project ID from the user, with billing on: `gcloud billing projects describe PROJECT_ID` | Follow the `google-cloud-recipe-onboarding` skill |

List everything you need to install, with the exact commands, and ask once. If the user
already told you to install what is missing, go ahead. Then check again and report what
is ready and what is left for the user.

If linking billing fails with `Cloud billing quota exceeded`, that billing account has
reached its project limit. Ask the user to choose another billing account, reuse an
existing project, or request more quota. Never unlink one of their projects to make room.

**Google Cloud CLI**

- First look for an existing copy, such as `~/google-cloud-sdk/bin/gcloud`. If there is
  one, use its full path instead of installing another.
- macOS with Homebrew: `brew install --cask gcloud-cli`
- Anything else: follow the [install guide](https://docs.cloud.google.com/sdk/docs/install-sdk)
  for that system. Run its `install.sh` with `--quiet --path-update=true
  --usage-reporting=false` so it does not stop for input.
- If `gcloud` is still not found afterwards, ask the user to open a new terminal.

**Plugin**

- Antigravity: `agy plugin install google-cloud-developer`
- Claude Code: `claude plugin marketplace add google/skills`, then
  `claude plugin install google-cloud-developer@google-plugins`
- Codex: `codex plugin marketplace add google/skills`, then
  `codex plugin add google-cloud-developer@google-plugins`
- Cursor: `cursor-agent plugin marketplace add https://github.com/google/skills`, then ask
  the user to open **Customize**, find Google Cloud Developer and select **Install**
- GitHub Copilot CLI: `copilot plugin marketplace add google/skills`, then
  `copilot plugin install google-cloud-developer@google-plugins`
- Any other agent: see the table in [NOTES.md](NOTES.md#where-the-plugin-works), if present

A new plugin loads in the next session, so ask the user to restart the agent. Outside
Antigravity, documentation search also needs a key; the plugin page has the steps. Never
ask the user to paste a password or key into the chat.

## Before you act

1. Get the project ID and region from the user. Never guess a project or rely on
   the active `gcloud` default. Use `us-central1` only if the user has no preference.
2. Open the matching playbook below. Read only the one you need.
3. Load every skill it names **before you write code or propose commands**. Most are
   not installed: fetch those with `finding-google-skills`. Skip one only if the
   fetch fails, and say so. Never describe a skill you have not read.
4. Check product facts with `retrieving-developer-knowledge`, and command syntax
   with `gcloud help <full command>`. Do not trust remembered flags or model IDs.

## Playbooks

| Task | Playbook |
| :--- | :--- |
| Any request to learn, a lesson number, or the user's own idea | [tutorials](playbooks/tutorials.md) |
| Use this setup in every project | [take-home](playbooks/take-home.md) |
| Create a bucket or table, deploy a static site, read logs, clean up | [everyday-tasks](playbooks/everyday-tasks.md) |
| Web app that stores user uploads | [upload-app](playbooks/upload-app.md) |
| Public front end handing work to a private background service | [event-driven-app](playbooks/event-driven-app.md) |
| Classify text with Gemini, store it in BigQuery, debug from logs | [gemini-bigquery-app](playbooks/gemini-bigquery-app.md) |
| AI agent that uses tools | [ai-agent](playbooks/ai-agent.md) |
| Chatbot that answers from documents | [document-chatbot](playbooks/document-chatbot.md) |
| Voice assistant | [voice-assistant](playbooks/voice-assistant.md) |
| Deploy automatically from GitHub, or undo a release | [auto-deploy](playbooks/auto-deploy.md) |
| Monitoring and alerts for a live app | [monitoring](playbooks/monitoring.md) |
| Find and cut cloud costs | [cost-review](playbooks/cost-review.md) |
| Review the security of something already built | [security-review](playbooks/security-review.md) |
| Design a production system from a business brief | [production-architecture](playbooks/production-architecture.md) |

## Ask first

Show the exact command and wait for a clear yes before you:

- enable an API
- change any IAM policy, role or binding
- delete or overwrite anything, including `gcloud storage rm` and `bq rm`
- change billing, organization or KMS settings (reading them is fine)
- run `terraform apply`
- install the `gcloud` CLI, its components or a plugin

Group related commands into one approval request. A request to build something is
not approval for these steps. The user runs `gcloud auth login` and
`gcloud auth application-default login` themselves.

## Running commands

- Run one `gcloud` command per call, with no pipes, chaining or `$(...)`. Read a
  value from one call and paste it into the next.
- Pass `--project` and `--quiet` every time, and `--region` or `--location` where
  the command takes one. `--quiet` also skips delete confirmations, so get
  approval before you run the command.
- Never run a bare `list`. Use `--limit`, `--filter` or `--format`. To find field
  names, run `--limit=1 --format=json` once, then request only those fields.
- Add `--condition=None` to `gcloud projects add-iam-policy-binding`. Without it,
  the command fails under `--quiet` on projects that have conditional bindings.
- If a command's help lists `--dry-run` or `--validate-only`, run it that way first.
- Run `bq query --dry_run` and report the bytes before running a query.

## Defaults for everything you build

- **No keys in the app.** Never create service account JSON keys or Gemini API keys. Use
  Application Default Credentials locally and an attached service account on
  Cloud Run. Never set `GOOGLE_APPLICATION_CREDENTIALS` on a Cloud Run service.
- **One service account per service**, with roles granted on the bucket, topic,
  dataset or service. Use a project-level role only where nothing narrower exists.
  Never grant `roles/editor` or run a service as the default Compute Engine account.
- **Private by default.** Buckets get uniform bucket-level access and public access
  prevention. Services get `--no-allow-unauthenticated` unless the user asked for
  a public one.
- **Bounded cost.** Scale to zero, and set `--max=3` for prototypes. It caps the
  whole service; `--max-instances` caps only one revision.
- **Source deploys** (`--source`) build as the default Compute Engine account unless you
  pass `--build-service-account`. The build account needs `roles/run.builder`, so
  include that grant in your first approval request.
- **Health checks at `/health`, never `/healthz`.** Cloud Run reserves some paths
  ending in `z`.
- **Containers** run as a non-root user and listen on `$PORT`.
- **Input** is validated on the server, with size limits, and escaped on output.
- **Logs** are one JSON object per line with `severity` and a correlation ID. Never
  log personal data.

## Done means verified

1. Local tests pass before you deploy. Give the app a mode that runs without
   cloud credentials. If packages are missing, install them in a virtual
   environment inside the project. If the tests cannot run, say so and do not
   deploy.
2. After deploying, run the playbook's checks against the live service and show the
   real output. Never report an expected result as an observed one.
3. If a check fails or was skipped, say so.
4. List every billable resource you created and offer to clean up. Delete only
   what you created in this task.
