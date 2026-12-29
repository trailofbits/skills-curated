# Failure taxonomy behind the debugging gate

1. **Same symptom, three diseases** — 429 / 403 / connection-reset look identical in a log line. One was an expired credential, one a per-bucket rate limit, one a network path. Treating them as "flaky network" wasted the first fix attempt. Rule: classify at the response-header level before retrying anything.
2. **One failure maps the boundary** — a multi-component pipeline failed once; probing component-by-component took 4 rounds. A full-boundary probe (all stages instrumented at once) would have localized it in 1. Rule: after the first failure, probe the whole boundary, not the next layer.
3. **3 rounds without change = stop and escalate** — three blind retries of the same click produced three identical screenshots. The tool had to force a STOP. Rule: encoded in the gate, not left to judgement.
