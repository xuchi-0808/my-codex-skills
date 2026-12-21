#!/usr/bin/env python3
import argparse
import os
import re
import sys
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[1] / "skills"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def sources():
    if SKILLS.is_symlink():
        raise ValueError("The skills directory must be a real directory inside the repository")
    result = {}
    for source in sorted(SKILLS.iterdir()):
        if source.name.startswith("."):
            continue
        entry = source / "SKILL.md"
        if not NAME.fullmatch(source.name) or len(source.name) > 64:
            raise ValueError(f"Invalid skill directory name: {source.name}")
        if source.is_symlink() or entry.is_symlink() or not entry.is_file():
            raise ValueError(f"{source.name} requires a regular SKILL.md file and a non-symlink directory")
        result[source.name] = source
    if not result:
        raise ValueError("No installable skills found in this repository")
    return result


def install(names, apply):
    collection = sources()
    home = Path.home()
    target = home / ".agents" / "skills"
    legacy = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser() / "skills"
    roots = {target.resolve(), legacy.resolve()}
    pending = []
    conflicts = []
    for name in dict.fromkeys(names or collection):
        if name not in collection:
            raise ValueError(f"Skill not found in this repository: {name}")
        source = collection[name]
        existing = [root / name for root in roots if os.path.lexists(root / name)]
        if not existing:
            pending.append((target / name, source))
        elif len(existing) == 1 and existing[0].is_symlink() and existing[0].resolve() == source:
            print(f"linked  {existing[0]}")
        else:
            conflicts.extend(existing)
    if conflicts:
        raise ValueError("Path conflicts found. No links were created.\n" + "\n".join(map(str, conflicts)))
    if apply and pending:
        target.mkdir(parents=True, exist_ok=True)
    for destination, source in pending:
        if apply:
            destination.symlink_to(source, target_is_directory=True)
        print(f"{'linked' if apply else 'pending'}  {destination} -> {source}")


def main():
    parser = argparse.ArgumentParser(description="Preview or create symlinks to skills in this repository")
    parser.add_argument("--apply", action="store_true", help="Create missing symlinks (default is preview only)")
    parser.add_argument("names", nargs="*", help="Skill directory names to link (default is all)")
    args = parser.parse_args()
    try:
        install(args.names, args.apply)
    except (OSError, RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
