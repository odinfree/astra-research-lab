"""Bind project-relative files to a replayable SHA-256 manifest. Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def local(name):
    if not isinstance(name, str):
        raise ValueError("expected a project-relative path")
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or str(path) != name:
        raise ValueError(f"expected a normalized relative path: {name!r}")
    if not path.resolve().is_relative_to(Path.cwd()):
        raise ValueError(f"path escapes the project: {name!r}")
    return path


def file_hash(name):
    path = local(name)
    if not path.is_file():
        raise ValueError(f"missing or non-regular file: {name!r}")
    return digest(path)


def unique_pairs(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate manifest key")
    return data


def freeze(path, names):
    if len(names) != len(set(names)):
        raise ValueError("duplicate file")
    bound = {name: file_hash(name) for name in names}
    with path.open("x", encoding="utf-8") as target:
        json.dump(bound, target, indent=2, sort_keys=True)
        target.write("\n")
    return len(bound)


def check(path, expected, unbound=False):
    if (expected is None) != unbound:
        raise ValueError("pass --sha256 with a trusted digest, or --unbound "
                         "to compare the files with the manifest alone")
    if not path.is_file():
        raise ValueError("manifest must be a regular file")
    data = path.read_bytes()
    if expected is not None and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("manifest digest mismatch")
    bound = json.loads(data.decode("utf-8"), object_pairs_hook=unique_pairs)
    if not isinstance(bound, dict) or not bound:
        raise ValueError("expected a nonempty manifest")
    for name, value in bound.items():
        if file_hash(name) != value:
            raise ValueError(f"file changed: {name!r}")
    return len(bound)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    create = modes.add_parser("freeze")
    create.add_argument("manifest")
    create.add_argument("files", nargs="+")
    verify = modes.add_parser("check")
    verify.add_argument("manifest")
    verify.add_argument("--sha256", help="expected digest from a separate trusted record")
    verify.add_argument("--unbound", action="store_true",
                        help="no trusted digest: detects changed files, not a changed manifest")
    args = parser.parse_args()
    try:
        path = local(args.manifest)
        if args.mode == "freeze":
            count, label = freeze(path, args.files), "freeze OK"
        else:
            count = check(path, args.sha256, args.unbound)
            label = "check UNBOUND" if args.unbound else "check OK"
        print(f"{label} | files={count} | manifest_sha256={digest(path)}")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
