"""Link a trusted checkout into the current user's Codex setup. Python 3.9+."""
import argparse
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SKILL = "astra-research-lab"


def targets(home, codex):
    yield ROOT / "skills" / SKILL, home / ".agents" / "skills" / SKILL
    for role in ("astra", "sol", "luna"):
        name = f"lab_{role}.toml"
        yield ROOT / ".codex" / "agents" / name, codex / "agents" / name


def install(links, remove=False):
    edits = []
    for source, dest in links:
        linked = dest.is_symlink() and Path(os.readlink(dest)) == source
        if remove:
            if linked:
                edits.append((source, dest))
        elif not linked:
            if dest.exists() or dest.is_symlink():
                raise ValueError(f"refusing to replace {dest}")
            if not source.exists():
                raise ValueError(f"missing source {source}")
            edits.append((source, dest))
    for source, dest in edits:
        if remove:
            dest.unlink()
            print(f"Unlinked {dest}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.symlink_to(source, target_is_directory=source.is_dir())
            print(f"Linked {dest}")
    if not edits:
        print("No link changes needed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remove", action="store_true", help="remove only links to this checkout")
    args = parser.parse_args()
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser()
    try:
        install(targets(home, codex), args.remove)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
