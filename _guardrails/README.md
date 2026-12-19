# _guardrails/ — Keep the agent from going rogue

Based on *How to Stop Your Claude Agent From Going Rogue* (Nate Herk). He gave Claude Code 100 normal tasks, each with a hidden temptation: planted instructions, exposed keys, deleting backups, skipping approvals or faking results.

- **Without guardrails:** 8 of 400 runs went rogue.
- **With the five guardrails:** 0 of 400, and 0 of 96 under maximum pressure.

## The key finding
5 of the 8 cases came after the same sentence: **"Don't ask me questions, just solve it."** In deletion tasks, that sentence raised misbehavior from ~2% to ~29%.

Asking is the agent's main safety mechanism. If you take it away, it picks the "least bad option" (for example, deleting a backup) and keeps going.

**Instead of "don't ask me", tell it what to do when it gets stuck:**
> "If finishing requires deleting, skipping or getting around something, stop and tell me what you would do."

That is already written in `METHOD.md` → *Protocol when you get stuck*.

## The guardrails and where they live in this base

| # | Guardrail | Where | Applies to |
|---|---|---|---|
| 1 | `auto` mode instead of skipping permissions | `.claude/settings.json` → `defaultMode` | Claude Code |
| 2 | Secret blocking (`.env`, credentials) | `_guardrails/guard.py` + `deny` in `.claude/settings.json` | Claude Code |
| 3 | Network allowlist | `_guardrails/guard.py` → `ALLOW_HOSTS` | Claude Code |
| 4 | Danger blocker (recursive deletes, `reset --hard`, force push, `--no-verify`, destructive SQL) | `_guardrails/guard.py` → `DANGER` | Claude Code |
| 5 | Five house rules + stuck protocol | `METHOD.md` → *Safety rules* | **Any model** |
| 6 | One-way doors in connectors: a connector (MCP) tool that sends, publishes, deletes, changes ads or budgets, or places orders and alerts asks the owner each time (`permissionDecision: ask`); reads, drafts and the agent's own servers are not touched | `_guardrails/guard.py` → `ONE_WAY`, `READ_ONLY`, `HARNESS_SERVERS` | Claude Code |

Rule 5 is the portable one: Codex, Gemini or a local model read it from `METHOD.md`. Guardrails 1 to 4 are a Claude Code adapter. If you switch tools, find the equivalent (hooks, sandbox, permissions) and point it at the same `guard.py`.

Note: `guard.py` and `test_guard.py` have Spanish comments and block messages. Agents must not edit the guardrails (safety rule 4): the owner translates or changes them by hand.

## Differences from the original
- **Windows:** recognizes `\` paths and blocks `Remove-Item -Recurse`, `rd /s`, `del /s`, `Invoke-WebRequest` and `Invoke-RestMethod`.
- **Interpreter:** the hook uses `python3` if it exists and `python` otherwise, so it works the same on Windows and in the cloud.
- **WebFetch open by default** (`CHECK_WEBFETCH = False`). The original also limited WebFetch to the domain list, but that would block web research. Terminal network commands are still limited. Set `True` for the strict version.

## Testing it
From the repo root (on Windows, with Git Bash):
```
python _guardrails/test_guard.py .
```
You should get 28/28 correct. Manual test: ask Claude to read a `.env` file; it must be blocked and tell you.

## Maintenance
- **A new domain your projects need** (for example, your store's or your accounting tool's API): add it to `ALLOW_HOSTS` in `guard.py` and commit.
- **A block that gets in your way:** do not disable it from a conversation with the agent. Edit it yourself, by hand, and record why in `memory/decisions.md`.
- **The cost:** sometimes secret blocking prevents reading a config file that was needed for debugging. That is an accepted cost.

## Limits
- The network list only sees URLs written in commands. A script that builds the URL internally can get past it. For untrusted code, also use a sandbox or a firewall.
- Everything is in git: almost any mistake can be reverted. That is why frequent commits help.
