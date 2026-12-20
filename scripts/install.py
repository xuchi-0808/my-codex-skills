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
        raise ValueError("skills 目录必须在仓库中")
    result = {}
    for source in sorted(SKILLS.iterdir()):
        if source.name.startswith("."):
            continue
        entry = source / "SKILL.md"
        if not NAME.fullmatch(source.name) or len(source.name) > 64:
            raise ValueError(f"目录名不符合规范 {source.name}")
        if source.is_symlink() or entry.is_symlink() or not entry.is_file():
            raise ValueError(f"{source.name} 缺少独立的 SKILL.md 或使用了外部链接")
        result[source.name] = source
    if not result:
        raise ValueError("仓内没有可安装的 Skill")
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
            raise ValueError(f"仓内没有 {name}")
        source = collection[name]
        existing = [root / name for root in roots if os.path.lexists(root / name)]
        if not existing:
            pending.append((target / name, source))
        elif len(existing) == 1 and existing[0].is_symlink() and existing[0].resolve() == source:
            print(f"已链接  {existing[0]}")
        else:
            conflicts.extend(existing)
    if conflicts:
        raise ValueError("同名路径冲突，本次未做改动\n" + "\n".join(map(str, conflicts)))
    if apply and pending:
        target.mkdir(parents=True, exist_ok=True)
    for destination, source in pending:
        if apply:
            destination.symlink_to(source, target_is_directory=True)
        print(f"{'已链接' if apply else '待链接'}  {destination} -> {source}")


def main():
    parser = argparse.ArgumentParser(description="在用户级目录链接仓内 Skill，默认只预览")
    parser.add_argument("--apply", action="store_true", help="实际创建缺少的链接")
    parser.add_argument("names", nargs="*", help="可指定一个或多个目录名，默认全选")
    args = parser.parse_args()
    try:
        install(args.names, args.apply)
    except (OSError, RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
