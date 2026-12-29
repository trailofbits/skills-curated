# agent-gate-skills

An agentic skills pack with one idea at its core: **your coding agent must pass a gate before it is allowed to claim success.**

Free, open (MIT). Works with Claude Code, Cursor, Codex, and any harness that reads `SKILL.md`-style instruction files.

## The difference

Most skills teach your agent *how to work* (plan, execute, debug). Those exist and are great. This pack adds the missing layer on top: **gates that make claims verifiable before they leave the agent** — completion claims, bug-fix claims, external posts, bug reports. Each skill encodes hard rules from thousands of hours of adversarial verification work (security disclosures, standards contributions, cross-implementation replay testing).

## Skills

| Skill | Gate it enforces |
|---|---|
| `verification-gate` | No completion claim without fresh evidence in the current message; every factual claim gets a self-refutation pass; FAIL = no release |
| `systematic-debugging-gate` | Four-phase root-cause investigation before any fix; one failure → full-boundary probe, never layer-by-layer blind retries |
| `browser-dom-semantics` | DOM semantic layer only; pixel clicks reserved for native dialogs; escalate after 2 unresponsive rounds |
| `github-issue-discipline` | Attribution verification, assertion-grade triage, read-back reconciliation after posting |
| `untrusted-parse-gate` | Model-generated JSON and self-reported tool manifests pass four defense lines before they are trusted: duplicate keys fail loudly, bounded depth, string-aware object scanning, strictly typed manifest bounds. Methodology credit garak (NVIDIA, MIT). |

## Install (one command, self-verifying)

```bash
curl -fsSL https://raw.githubusercontent.com/DSHCorrectover/agent-gate-skills/main/install.sh | sh
```

or, pinned to a local path:

```bash
git clone https://github.com/DSHCorrectover/agent-gate-skills.git && sh agent-gate-skills/install.sh
```

The installer verifies its own work (4/4 skill files present and on-topic, non-zero exit on any miss) — the same discipline the skills enforce. Claude Code reads `~/.claude/skills/` automatically; for other harnesses, point your skills path at the install directory.

## Commercial Services

If you're running agents in production and need independent verification of their claims — security audits of agent/MCP integrations, replayable evidence dossiers, conformance testing — contact **wangguigui@correctover.com**. Independent and re-verifiable by any third party, without access to us.

## Why a gate, not guidance

Guidance skills make your agent *better*; gates make its claims *checkable*. If your agent says "tests pass, ready to ship", the gate demands fresh evidence in the same message and a self-refutation pass — FAIL means the claim doesn't leave.

## License

MIT. Attribution notes inside each skill where methodology builds on obra/superpowers (MIT).

## Community
Reproducible verdicts, pilot inquiries, and the discussion floor live at **[correctover.com/community](https://correctover.com/community)** · GitHub Discussions: [correctover-scan](https://github.com/DSHCorrectover/correctover-scan/discussions/3)
