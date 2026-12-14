"""Replay the rounded-average witness against the direct definition."""
import json
import sys


def replay(witness):
    if not isinstance(witness, dict):
        raise ValueError("expected an object with path and rows")
    rows, path = witness.get("rows"), witness.get("path")
    if not isinstance(rows, list) or not isinstance(path, list):
        raise ValueError("expected path and rows lists")
    if len(rows) != 65536 or len(path) != 65536:
        raise ValueError("expected 65536 results and 65536 path entries")
    for index, value in enumerate(rows):
        a, b = divmod(index, 256)
        if path[index] not in ("rewrite", "fallback"):
            raise ValueError(f"a={a} b={b}: invalid path {path[index]!r}")
        expected = (a + b + 1) // 2
        if type(value) is not int or value != expected:
            raise ValueError(f"a={a} b={b}: expected {expected}, received {value!r}")
    ran = path.count("rewrite")
    if ran == 0:
        raise ValueError("the rewrite never ran: every result came from the fallback")
    if ran != len(rows):
        a, b = divmod(path.index("fallback"), 256)
        raise ValueError(f"rewrite covered {ran}/{len(rows)} inputs, first fallback at a={a} b={b}")
    return ran


if __name__ == "__main__":
    try:
        ran = replay(json.load(sys.stdin))
    except ValueError as exc:
        sys.exit(f"FAIL | {exc}")
    print(f"PASS | 65536/65536 cases | rewrite path on {ran}")
