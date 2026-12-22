#!/usr/bin/env python3
"""Point Codex at an all-V1 copy of its current model catalog.

The catalog named by the top-level `model_catalog_json` setting in
`<codex-home>/config.toml` is copied next to itself with a `-v1` name, every
model's `multi_agent_version` is set to `v1`, and `config.toml` is pointed at
the copy. The original catalog is left untouched for its owner (for example
Magpie) to keep rewriting.

  python3 make_v1_catalog.py            rebuild the -v1 copy and use it
  python3 make_v1_catalog.py --restore  point config.toml back at the original
  python3 make_v1_catalog.py --dry-run  report what would change, write nothing
"""

import argparse
import json
import os
import re
import shutil
import time
from pathlib import Path

CATALOG_LINE = re.compile(r'(?m)^model_catalog_json[ \t]*=[ \t]*"([^"]*)"[ \t]*$')
SUFFIX = "-v1"


def fail(message):
    raise SystemExit(f"error: {message}")


def un_v1(path):
    if path.stem.endswith(SUFFIX):
        return path.with_name(path.stem[: -len(SUFFIX)] + path.suffix)
    return path


def v1_copy(path):
    return path.with_name(path.stem + SUFFIX + path.suffix)


def backup_config(config):
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = config.with_name(f"{config.name}.bak-{stamp}-subagent-v1")
    shutil.copy2(config, backup)
    return backup


def set_catalog_path(config, new_path):
    text = config.read_text(encoding="utf-8")
    matches = CATALOG_LINE.findall(text)
    if len(matches) != 1:
        fail(f"expected exactly one top-level model_catalog_json line in {config}, found {len(matches)}")
    replacement = "model_catalog_json = " + json.dumps(str(new_path))
    updated = CATALOG_LINE.sub(lambda _match: replacement, text, count=1)
    temp = config.with_name(config.name + ".tmp")
    temp.write_text(updated, encoding="utf-8")
    os.chmod(temp, os.stat(config).st_mode & 0o777)
    os.replace(temp, config)


def main():
    parser = argparse.ArgumentParser(
        description="Build an all-V1 copy of the active Codex model catalog and point config.toml at it."
    )
    parser.add_argument(
        "--codex-home",
        default=os.environ.get("CODEX_HOME") or str(Path.home() / ".codex"),
        help="Codex home directory (default: CODEX_HOME or ~/.codex)",
    )
    parser.add_argument(
        "--source",
        help="catalog to copy; defaults to the tool-owned original behind model_catalog_json",
    )
    parser.add_argument(
        "--restore",
        action="store_true",
        help="point model_catalog_json back at the original catalog",
    )
    parser.add_argument("--dry-run", action="store_true", help="print the plan without writing")
    args = parser.parse_args()

    home = Path(args.codex_home).expanduser()
    config = home / "config.toml"
    if not config.is_file():
        fail(f"missing {config}")
    text = config.read_text(encoding="utf-8")
    matches = CATALOG_LINE.findall(text)
    if len(matches) != 1:
        fail(f"expected exactly one top-level model_catalog_json line in {config}, found {len(matches)}")
    current = Path(matches[0]).expanduser()
    source = Path(args.source).expanduser() if args.source else un_v1(current)
    target = v1_copy(source)

    if args.restore:
        if args.dry_run:
            print(f"would point model_catalog_json -> {source}")
            return
        backup = backup_config(config)
        set_catalog_path(config, source)
        print(f"restored model_catalog_json -> {source}")
        print(f"backup: {backup}")
        return

    if not source.is_file():
        fail(f"source catalog not found: {source}")
    catalog = json.loads(source.read_text(encoding="utf-8"))
    models = catalog.get("models") or []
    if not models:
        fail(f"{source} has no models")
    changed = []
    for model in models:
        if model.get("multi_agent_version") != "v1":
            changed.append(f"{model.get('slug')}: {model.get('multi_agent_version')} -> v1")
            model["multi_agent_version"] = "v1"

    print(f"source: {source}")
    print(f"target: {target}")
    for line in changed:
        print(f"  set {line}")
    if not changed:
        print("  all models are already v1")
    if args.dry_run:
        print("dry run: nothing written")
        return

    temp = target.with_name(target.name + ".tmp")
    with open(temp, "w", encoding="utf-8") as handle:
        json.dump(catalog, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    os.chmod(temp, 0o644)
    os.replace(temp, target)
    backup = backup_config(config)
    set_catalog_path(config, target)
    print(f"wrote {target}: {len(models)} models, all multi_agent_version=v1")
    print(f"config: {config} -> {target}")
    print(f"backup: {backup}")
    print("new root threads pick this up; existing threads keep their recorded version")


if __name__ == "__main__":
    main()
