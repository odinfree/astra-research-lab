"""Produce the witness for the rounded-average rewrite. Python 3.9+."""
import json
import sys


def reference(a, b):
    return (a + b + 1) // 2


def rewrite(a, b):
    return (a | b) - ((a ^ b) >> 1)


def floor_variant(a, b):
    return (a & b) + ((a ^ b) >> 1)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--rewrite"
    function, path = {"--rewrite": (rewrite, "rewrite"),
                      "--floor": (floor_variant, "rewrite"),
                      "--fallback": (reference, "fallback")}[mode]
    rows = [function(a, b) for a in range(256) for b in range(256)]
    print(json.dumps({"path": [path] * len(rows), "rows": rows}))
