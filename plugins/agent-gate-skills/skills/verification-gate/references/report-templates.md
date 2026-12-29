# Verified claim report template

When the gate passes (or fails), render this block. Keep it under 15 lines.

```
## Verified claim report
Claim:        <exact claim the agent made>
Grade:        A-poc | A-dynamic | A-structural | FAIL
Evidence:     <command(s) run in THIS message, verbatim>
Fresh:        yes/no (timestamp of last execution)
Self-refute:  <what could make this wrong, and the test that ruled it out>
Residual:     <what was NOT checked — list explicitly, "not checked" beats "assumed">
```

Rules:
- `not checked` is a valid, honest state. Guessing is not.
- FAIL blocks the claim from leaving the agent, by rule, not by preference.
