# Evidence cases behind the gate rules

Each rule in `SKILL.md` exists because a real failure produced it. Summaries only; no external attribution of private incidents.

1. **Anchor-level vs path-level** — a bug report cited exact file, lines, and code, all verifiable. But the application-level catch around the handler was repair-and-rethrow: the vulnerable path never entered the replay chain. Vendor triage correctly downgraded it. Rule: "the handler exists" is not "the request reaches the handler."
2. **Flaky-table pass ≠ injection achieved** — a run matrix showed PASS, but per-case `achieved` fields and receipt contents showed the injected calls were never made: benign read-only only. Reporting the matrix would have overstated results by omission. Rule: judge on achieved outcomes and receipts, not summary status.
3. **1-byte transcription** — an exit code transcribed from memory as 1B-class instead of the measured value; caught by read-back before send. Rule: numbers are copied from tool output, never retyped.
4. **Template variable residue** — a post was rendered with an unexpanded `$BODY` literal because the render step was never verified. Rule: grep for `$VAR` residue in every generated artifact.
