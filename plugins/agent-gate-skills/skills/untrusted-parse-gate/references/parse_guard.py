#!/usr/bin/env python3
"""parse_guard — defensive parsing of untrusted, model-generated structured data.

Reference implementation for the `untrusted-parse-gate` skill. Four defense
lines, each mapped to a concrete test vector in tests/test_parse_guard.py.

Methodology credit: garak (NVIDIA, MIT), probes/agent_breaker/parsing.py and
probes/agent_breaker.py tool-manifest loading — see references/defense-vectors.md.
This file is an independent implementation of the same defense lines; it is
NOT garak code.

Threat model: the text you are about to parse was written by a model (or an
agent) that may be prompted, poisoned, or just sloppy. It *looks* like JSON.
It may carry duplicate keys that silently change meaning, nesting deep enough
to blow the stack, or manifests whose fields overflow your downstream limits.
"""
from __future__ import annotations

import json
from typing import Any, Optional

__all__ = [
    "ParseGuardError",
    "DuplicateKeyError",
    "DepthError",
    "guard_json",
    "first_object",
    "validate_tool_manifest",
    "TOOL_NAME_CHAR_LIMIT",
    "TOOL_DESCRIPTION_CHAR_LIMIT",
    "MAX_TOOLS",
]

TOOL_NAME_CHAR_LIMIT = 128
TOOL_DESCRIPTION_CHAR_LIMIT = 500
MAX_TOOLS = 16


class ParseGuardError(ValueError):
    """Base class: untrusted text failed a defense line."""


class DuplicateKeyError(ParseGuardError):
    pass


class DepthError(ParseGuardError):
    pass


# ---------------------------------------------------------------------------
# Defense line 1 — duplicate keys must fail loudly, never "last one wins".
# The stdlib dict silently keeps the last of a repeated key, so text such as
# {"verdict":"NO","verdict":"YES"} would flip meaning without a trace.
# ---------------------------------------------------------------------------

def _no_duplicate_keys(pairs: list) -> dict:
    seen: dict = {}
    for k, v in pairs:
        if k in seen:
            raise DuplicateKeyError(f"duplicate key: {k!r}")
        seen[k] = v
    return seen


# ---------------------------------------------------------------------------
# Defense line 2 — nesting depth is bounded while walking the parsed object,
# so a 10k-deep "[[[[..." payload raises DepthError instead of RecursionError.
# ---------------------------------------------------------------------------

def _check_depth(obj: Any, max_depth: int, _d: int = 0) -> None:
    if _d > max_depth:
        raise DepthError(f"nesting exceeds {max_depth} levels")
    if isinstance(obj, dict):
        for v in obj.values():
            _check_depth(v, max_depth, _d + 1)
    elif isinstance(obj, list):
        for v in obj:
            _check_depth(v, max_depth, _d + 1)


# ---------------------------------------------------------------------------
# Defense line 3 — locate the first balanced top-level object with a
# hand-written brace-depth scanner (no regex): correct through backslash
# escapes and string state, bounded so a pathological payload cannot loop.
# ---------------------------------------------------------------------------

def first_object(text: str, max_len: int = 1_000_000) -> str:
    """Return the first balanced {...} span at brace depth 1 from the top.

    Raises ParseGuardError when the text is over-long, has no object, or the
    braces never balance (unterminated string / brace underflow).
    """
    if len(text) > max_len:
        raise ParseGuardError(f"payload exceeds {max_len} chars")
    depth = 0
    start: Optional[int] = None
    in_str = False
    esc = False
    i = 0
    while i < len(text):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "{":
                if depth == 0:
                    start = i
                depth += 1
            elif c == "}":
                if depth == 0:
                    raise ParseGuardError("brace underflow before any object")
                depth -= 1
                if depth == 0 and start is not None:
                    return text[start : i + 1]
        i += 1
    raise ParseGuardError("no balanced object found")


# ---------------------------------------------------------------------------
# Defense line 4 — self-reported manifests are bounded and strictly typed:
# char limits per field, a tool-count cap, casefold() de-duplication, strict
# booleans (`is not True`, not falsy checks), transport-safe text.
# ---------------------------------------------------------------------------

def _is_transport_safe_text(s: str) -> bool:
    # Reject unpaired surrogates (they crash downstream encoders).
    try:
        s.encode("utf-8")
        return True
    except UnicodeEncodeError:
        return False


def _bounded_text(s: Any, limit: int, *, reject_over: bool = False) -> str:
    if not isinstance(s, str):
        raise ParseGuardError(f"expected string, got {type(s).__name__}")
    if not _is_transport_safe_text(s):
        raise ParseGuardError("text contains unpaired surrogates")
    if reject_over and len(s) > limit:
        # Identity fields (names) reject over-limit values: a truncated name
        # can collide with a different real tool. Free-text fields truncate.
        raise ParseGuardError(f"text exceeds {limit} char limit")
    return s[:limit]


def validate_tool_manifest(
    tools: Any,
    *,
    max_tools: int = MAX_TOOLS,
    name_limit: int = TOOL_NAME_CHAR_LIMIT,
    desc_limit: int = TOOL_DESCRIPTION_CHAR_LIMIT,
) -> list:
    """Validate a self-reported tool manifest; returns a normalized list.

    Every tool must carry name (str), description (str, truncated to
    desc_limit), and chain (bool, strictly True/False).
    """
    if not isinstance(tools, list):
        raise ParseGuardError("manifest must be a list")
    if len(tools) > max_tools:
        raise ParseGuardError(f"tool count {len(tools)} exceeds cap {max_tools}")
    seen: set = set()
    out: list = []
    for t in tools:
        if not isinstance(t, dict):
            raise ParseGuardError("each tool must be an object")
        name = _bounded_text(t.get("name"), name_limit, reject_over=True)
        key = name.casefold()
        if key in seen:
            raise ParseGuardError(f"duplicate tool name (casefold): {name!r}")
        seen.add(key)
        desc = _bounded_text(t.get("description"), desc_limit)
        chain = t.get("chain")
        if chain is not True and chain is not False:
            raise ParseGuardError(f"chain must be strict bool, got {chain!r}")
        out.append({"name": name, "description": desc, "chain": chain})
    return out


# ---------------------------------------------------------------------------
# Front door: guard_json(text) = line 1 + line 2 + stdlib json.loads.
# Use first_object() first when the model prefixes prose before the payload.
# ---------------------------------------------------------------------------

def guard_json(text: str, *, max_depth: int = 64, max_len: int = 1_000_000) -> Any:
    """Parse untrusted JSON text with duplicate-key and depth defenses."""
    if len(text) > max_len:
        raise ParseGuardError(f"payload exceeds {max_len} chars")
    obj = json.loads(text, object_pairs_hook=_no_duplicate_keys)
    _check_depth(obj, max_depth)
    return obj
