# YYLO Ledger

Task management for coding agents: a reference skill for operating the
[YYLO Ledger](https://github.com/yylo-dev/yylo-ledger) task board — creating,
finding, updating, and marking tasks, managing dependencies, ordering
parallel work, and consolidating scattered task directories.

YYLO Ledger is the independent Git-native Record/task store used by
[YYLO](https://yylo.dev), a command-line orchestrator for coding agents.

## Installation

```
/plugin install yylo-ledger@skills-curated
```

Requires Node.js and the YYLO CLI (`npm install --global '@yylo/cli@latest'`);
`yy ledger` delegates to the separately installed YYLO Ledger CLI.

## Skills

| Skill | Invocation | Description |
|-------|------------|-------------|
| `ledger-tasks-yylo` | Model-invoked | Comprehensive guide for using YYLO Ledger task management: all commands (create, list, search, get, mark, update, archive, deps, ready, order, merge), dependency management, best practices, and workflow patterns. |

## Credits

Imported from [yylo-dev/yylo-skills](https://github.com/yylo-dev/yylo-skills)
(`skills/ledger-tasks-yylo`, upstream tag `v2.0.0`) by the
[YYLO team](https://yylo.dev). Licensed under the [MIT License](LICENSE).

Modifications from the original:

- Added `When to Use`, `When NOT to Use`, and `Prerequisites` sections to
  meet this marketplace's authoring guidelines
- Removed host-specific frontmatter (`enable-shell-directives`) and the
  `$ARGUMENTS` placeholder tail
- No changes to the reference content itself
