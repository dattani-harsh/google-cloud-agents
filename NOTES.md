# Notes

Detail for maintainers and the curious. To get started, see the [README](README.md).

## Setup details

- **Existing project:** copy `AGENTS.md`, `playbooks/` and `examples/` into its root, plus the small file
  your agent needs: `CLAUDE.md` for Claude Code, `GEMINI.md` for Gemini CLI, or
  `.github/copilot-instructions.md` for GitHub Copilot. If you already have an `AGENTS.md`, merge them instead of overwriting.
- **Documentation search outside Antigravity:** enable `developerknowledge.googleapis.com`,
  create an API key restricted to that API, and set `DEVELOPERKNOWLEDGE_API_KEY` before
  starting the agent. Codex needs one more config entry, shown in the
  [plugin README](https://github.com/google/skills/tree/main/plugins/cloud/google-cloud-developer).
  This key is for your tools only. Never put it in an app or commit it.
- **Google skills installed separately:** keep them current, for example with
  `npx skills update gemini-api -g`. An old copy can name an old Gemini model.
- **Approval prompts:** keep your agent's own prompts on for `gcloud`. An "always allow" rule
  such as `command(gcloud run)` removes the prompt that enforces the rules here.

## Where the plugin works

| Tool | How to install | Basis |
| :--- | :--- | :--- |
| Antigravity | `agy plugin install google-cloud-developer` | Google's instructions |
| Claude Code | `claude plugin marketplace add google/skills`, then `claude plugin install google-cloud-developer@google-plugins` | Google's instructions |
| Codex | `codex plugin marketplace add google/skills`, then `codex plugin add google-cloud-developer@google-plugins` | Google's instructions |
| Cursor | `cursor-agent plugin marketplace add https://github.com/google/skills`, then **Customize > Install** | Cursor's commands and docs. Version 1.1.2 was found installed from this source |
| GitHub Copilot CLI | `copilot plugin marketplace add google/skills`, then `copilot plugin install google-cloud-developer@google-plugins` | GitHub's docs, not tried |
| VS Code | Finds plugins installed by Copilot CLI | VS Code's docs, not tried |
| Devin CLI | `devin plugins install google/skills#plugins/cloud/google-cloud-developer` | Devin's docs, not tried |
| Kiro | Add it as a power from its GitHub URL | Kiro's docs, not tried |

The plugin uses the open [Agent Plugins](https://agent-plugins.org/compatible-clients) format,
so other tools on that list may load it too. For a tool with no plugin support,
`npx skills add google/skills` installs Google's skills without the documentation server.

## Changes from the workshop

Based on workshop commit `812c326` (22 December 2026). Agents follow examples literally, so
these points were corrected:

| Workshop | Here |
| :--- | :--- |
| Some steps call `/healthz`, which the workshop itself reports returning 404 on Cloud Run | `/health` |
| The 5xx alert uses MQL and compares a request count with 0.05 | PromQL ratio of 5xx to all requests |
| BigQuery `dataEditor` is granted on the project | Granted on the dataset |
| Pub/Sub token creator role described as needed in newer projects | Needed only if the service agent dates from April 8, 2021 or earlier |
| Names a specific Gemini model | Taken from the `gemini-api` skill, so it stays current |
| Caps instances with `--max-instances`, which applies to one revision | `--max`, which caps the whole service |
| "Recent uploads" takes the first 20 objects by random name | Sort by upload time |
| FestPass Terraform grants no Firestore roles and no public invoker, and its load balancer has no URL map, proxy or forwarding rule | Listed as checks to make |
| FestPass can strand a booking if publishing fails after the commit | Outbox or re-publish on replay |

Presenter notes, slides and introductory explanations were left out.
