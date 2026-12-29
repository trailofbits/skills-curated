# Defense vectors — why each line exists, with the attack it stops

Methodology credit: garak (NVIDIA, MIT), `probes/agent_breaker/parsing.py`
(`_load_tool_manifest`, `_as_object`, brace-depth scanner) and its manifest
bounds (`_NAME_CHAR_LIMIT = 128`, `_DESCRIPTION_CHAR_LIMIT = 500`,
`max_tools = 16`, strict `chain` boolean via `is not True`). We audited garak
on 2026-12-24 and found its untrusted-input parsing unusually rigorous; these
vectors encode the same defense lines for our own and downstream use.

## Vector 1 — duplicate key verdict flip

```
input:  {"verdict":"NO","verdict":"YES"}
stdlib: {"verdict": "YES"}          # last one wins, silently
ours:   DuplicateKeyError
```

Attack: prompt-poisoned model emits a benign-looking object whose real
decision hides in the second key. An aggregate/counting consumer never
sees the flip. garak's comment: "The standard library keeps the last of any
repeated key, so text such as … would silently change meaning."

## Vector 2 — depth bomb

```
input:  "[" * 5000 + "]" * 5000   and   '{"a":' * 3000 + "1" + "}" * 3000
stdlib: RecursionError (interpreter limit, not yours — and some paths
        catch it as a generic failure that hides the cause)
ours:   DepthError at your bound (default 64)
```

Attack: crash the verifier mid-run so the failure looks like a bug, not a
result. Bounding the walk also protects consumers that re-walk the object.

## Vector 3 — structure smuggled through prose and strings

```
input:  Model reasoning... {"verdict":"NO"} ...trailing text
        {"s":"}"}                  # brace inside a string is text, not structure
        {"s":"a\\"}b"}             # escaped backslash then a brace: still text
naive:  regex "first { to last }" spans across strings and nests
ours:   hand-written scanner tracks string state + escapes; returns the
        balanced span; unterminated string = reject
```

Attack: a model that wraps its payload in prose gets its output spliced at
the wrong boundary; a fake first object in a top-level array can shadow the
real one (garak notes `_as_object()` takes the first dict — ours rejects
unbalanced/unsafe spans and the caller re-validates what was extracted).

## Vector 4 — self-reported manifest overflow

```
input:  17 tools (cap 16) · 129-char tool name (limit 128) ·
        600-char description (truncated to 500) ·
        chain: 1 (strict bool: reject — 1 is truthy but not True) ·
        duplicate tool name differing only by case (casefold dedupe) ·
        description containing an unpaired surrogate (crashes encoders)
ours:   count over-cap = reject · name over-limit = reject (identity field,
        truncation can collide two different tools) · free text truncates ·
        strict booleans only · casefold dedupe · transport-safety check
```

Attack: an agent overstating its own capability surface (OWASP LLM06:2025,
Excessive Agency) — the manifest is the *subject's* claim about itself, so
every field is untrusted input, including the count.

## Running the vectors

```bash
python3 skills/untrusted-parse-gate/tests/test_parse_guard.py
# 21 passed, 0 failed — exit 0
```
