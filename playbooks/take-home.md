# Use these instructions in every project

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** a developer who wants this setup to keep working in their other projects.

1. Copy the folder that holds `AGENTS.md`, `playbooks/` and `examples/` to `~/google-cloud-agents`. If
   that folder already exists, ask before replacing it.
2. Add this line to the harness's own global file, with the full path instead of `~`.
   Append it; never replace what is there, and skip it if the line is already present.

   > For any task that touches Google Cloud, first read ~/google-cloud-agents/AGENTS.md and
   > follow it. Its playbooks are in the same folder.

   | Harness | Global file |
   | :--- | :--- |
   | Antigravity | `~/.gemini/AGENTS.md` |
   | Claude Code | `~/.claude/CLAUDE.md` |
   | Codex | `~/.codex/AGENTS.md`, or `~/.codex/AGENTS.override.md` if that exists |
   | Cursor | None. Ask the user to paste the line into **Customize > Rules** as a User Rule |

3. Check that the `google-cloud-developer` plugin is installed for the user, not only for
   this project.

Show the changes and ask once before you make them. The harness may ask permission the
first time it reads the folder from another project.

**Verify:** open a new session in a different folder and ask "What are your rules for
Google Cloud?" The answer should mention asking before cloud changes.
