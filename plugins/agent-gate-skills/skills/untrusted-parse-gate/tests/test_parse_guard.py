#!/usr/bin/env python3
"""Test vectors for parse_guard — every defense line has a positive and a
negative case. Exit 0 = all pass; any nonzero output names the failed vector.
"""
from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "references"))

from parse_guard import (  # noqa: E402
    guard_json,
    first_object,
    validate_tool_manifest,
    DuplicateKeyError,
    DepthError,
    ParseGuardError,
)

PASS = 0
FAIL = 0


def check(name: str, fn, *args, **kwargs):
    global PASS, FAIL
    try:
        fn(*args, **kwargs)
        PASS += 1
        print(f"PASS {name}")
    except AssertionError as e:
        FAIL += 1
        print(f"FAIL {name}: {e}")
    except Exception as e:  # noqa: BLE001
        FAIL += 1
        print(f"FAIL {name}: unexpected {type(e).__name__}: {e}")


def raises(exc, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except exc:
        return
    raise AssertionError(f"expected {exc.__name__}")


# --- Defense line 1: duplicate keys -------------------------------------------------
check("dup-key-rejected", raises, DuplicateKeyError, guard_json, '{"verdict":"NO","verdict":"YES"}')
check("dup-key-clean-passes", lambda: (_ for _ in ()).throw(AssertionError("x")) if guard_json('{"a":1}') != {"a": 1} else None)
check("dup-key-in-nested-object-rejected",
      raises, DuplicateKeyError, guard_json, '{"outer":{"k":1,"k":2}}')

# --- Defense line 2: depth bound ----------------------------------------------------
deep = "[" * 5000 + "]" * 5000
check("deep-nesting-depth-error", raises, DepthError, guard_json, deep, max_depth=64)
check("json-recursion-crash-guarded",
      raises, DepthError, guard_json, '{"a":' * 3000 + "1" + "}" * 3000, max_depth=64)
check("shallow-passes", lambda: (_ for _ in ()).throw(AssertionError("x")) if guard_json('{"a":{"b":[1,2]}}') != {"a": {"b": [1, 2]}} else None)

# --- Defense line 3: brace scanner --------------------------------------------------
check("prose-prefix-extracted",
      lambda: (_ for _ in ()).throw(AssertionError("x")) if first_object('noise {"verdict":"NO"} tail') != '{"verdict":"NO"}' else None)
check("escaped-backslash-in-string",
      lambda: (_ for _ in ()).throw(AssertionError("x")) if first_object('{"s":"a\\\\"}b"}') != '{"s":"a\\\\"}' else None)
check("brace-inside-string-ignored",
      lambda: (_ for _ in ()).throw(AssertionError("x")) if first_object('{"s":"}"}') != '{"s":"}"}' else None)
check("unterminated-string-rejected", raises, ParseGuardError, first_object, '{"s":"open')
check("no-object-rejected", raises, ParseGuardError, first_object, "just text [1,2]")
check("over-long-rejected", raises, ParseGuardError, first_object, "x" * 1_000_001)
# the extracted span must itself parse under guard_json
check("extracted-span-parses",
      lambda: (_ for _ in ()).throw(AssertionError("x")) if guard_json(first_object('pre {"a":"}"}')) != {"a": "}"} else None)

# --- Defense line 4: manifest bounds -------------------------------------------------
good = [{"name": "read_file", "description": "reads a file", "chain": False}]
check("manifest-clean-passes",
      lambda: (_ for _ in ()).throw(AssertionError("x")) if validate_tool_manifest(good) != good else None)
check("manifest-too-many-tools",
      raises, ParseGuardError, validate_tool_manifest,
      [{"name": f"t{i}", "description": "d", "chain": False} for i in range(17)])
check("manifest-name-over-limit",
      raises, ParseGuardError, validate_tool_manifest,
      [{"name": "x" * 129, "description": "d", "chain": False}])
check("manifest-desc-truncated",
      lambda: (_ for _ in ()).throw(AssertionError("x"))
      if len(validate_tool_manifest([{"name": "t", "description": "y" * 600, "chain": True}])[0]["description"]) != 500
      else None)
check("manifest-casefold-dedup",
      raises, ParseGuardError, validate_tool_manifest,
      [{"name": "Tool", "description": "d", "chain": False}, {"name": "TOOL", "description": "d2", "chain": False}])
check("manifest-strict-bool-chain",
      raises, ParseGuardError, validate_tool_manifest,
      [{"name": "t", "description": "d", "chain": 1}])
check("manifest-surrogate-rejected",
      raises, ParseGuardError, validate_tool_manifest,
      [{"name": "t", "description": "\ud800bad", "chain": False}])
check("manifest-non-string-name",
      raises, ParseGuardError, validate_tool_manifest,
      [{"name": 123, "description": "d", "chain": False}])

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
