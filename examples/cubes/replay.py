"""Check a JSON witness on stdin using direct modular exponentiation."""
import json
import sys


def replay(rows):
    if not isinstance(rows, list) or len(rows) != 7:
        raise ValueError("expected seven results in input order")
    for x, value in enumerate(rows):
        expected = pow(x, 3, 7)
        if type(value) is not int or value != expected:
            raise ValueError(f"x={x}: expected {expected}, received {value!r}")
    if set(rows) != {0, 1, 6}:
        raise ValueError("the claimed image is incorrect")


if __name__ == "__main__":
    try:
        replay(json.load(sys.stdin))
    except ValueError as exc:
        sys.exit(f"FAIL | {exc}")
    print("PASS | 7/7 cases | image={0,1,6}")
