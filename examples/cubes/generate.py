"""Produce a seven-entry witness using finite differences."""
import json


def generate():
    cube, delta, second = 0, 1, 6
    for _ in range(7):
        yield cube
        cube, delta, second = (cube + delta) % 7, (delta + second) % 7, (second + 6) % 7


if __name__ == "__main__":
    print(json.dumps(list(generate())))
