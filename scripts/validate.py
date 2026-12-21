#!/usr/bin/env python3
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

from install import SKILLS, sources

sys.path.insert(0, str(SKILLS / "skill-updates" / "scripts"))
from upstreams import INCLUDED, UNVERSIONED, load_records

try:
    import yaml
except ImportError:
    sys.exit("Validation requires a Python 3 environment with PyYAML installed.")


def validate_sources(collection):
    root = SKILLS.parent
    source_path = root / "SOURCES.md"
    records = load_records(source_path)
    notes = set(re.findall(r"^## ([a-z0-9-]+)$", source_path.read_text(encoding="utf-8"), re.M))
    readme = (root / "README.md").read_text(encoding="utf-8")
    origins = dict(re.findall(
        r"^\|\s*\[([a-z0-9-]+)\]\(skills/\1/SKILL\.md\)\s*\|\s*([^|]+?)\s*\|", readme, re.M
    ))
    for name, record in records.items():
        if (record.mode == INCLUDED) != (name in collection):
            raise ValueError(f"{name}: mode in SOURCES.md does not match the contents of skills/")
    for name in collection:
        origin = origins.get(name)
        if not origin:
            raise ValueError(f"{name}: missing origin in README.md")
        record = records.get(name)
        if not record and origin == "Original":
            continue
        if record:
            if origin != f"[{record.author} · {record.version}](SOURCES.md#{name})":
                raise ValueError(f"{name}: README.md attribution or version differs from SOURCES.md")
        elif not re.fullmatch(rf"Adapted from \[[^\[\]]+\]\(SOURCES\.md#{name}\)", origin):
            raise ValueError(f"{name}: expected an original skill, documented adaptation, or pinned source")
        if name not in notes:
            raise ValueError(f"{name}: missing source notes in SOURCES.md")
    return records


def validate_entry(directory, source):
    text = (directory / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"\A---\n(.+?)\n---\n", text, re.DOTALL)
    if not header or not text[header.end():].strip():
        raise ValueError("SKILL.md needs YAML front matter and body text")
    metadata = yaml.safe_load(header.group(1))
    if not isinstance(metadata, dict) or metadata.get("name") != directory.name:
        raise ValueError("The skill name must match the directory name")
    description = metadata.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        raise ValueError("The description must contain 1 to 1024 characters")
    if description.strip().startswith("[TODO:") or re.search(r"[<>]", description):
        raise ValueError("The description contains a placeholder or angle brackets")
    if source:
        details = metadata.get("metadata")
        if not isinstance(details, dict) or details.get("author") != source.author:
            raise ValueError(f"{directory.name}: metadata.author differs from SOURCES.md")
        if str(details.get("version", UNVERSIONED)) != source.version:
            raise ValueError(f"{directory.name}: metadata.version differs from SOURCES.md")
        if metadata.get("license") != source.license:
            raise ValueError(f"{directory.name}: license differs from SOURCES.md")
        if f"({source.url})" not in text[header.end():]:
            raise ValueError(f"{directory.name}: SKILL.md must link to the source pinned in SOURCES.md")
    for item in directory.rglob("*"):
        relative = item.relative_to(directory)
        if {"node_modules", "__pycache__", ".venv"}.intersection(relative.parts):
            continue
        if item.is_symlink():
            raise ValueError(f"Symlink inside the skill directory: {relative}")
        if item.suffix == ".py":
            ast.parse(item.read_bytes(), filename=str(item))
        if item.suffix == ".json":
            json.loads(item.read_text(encoding="utf-8"))
        if item.name == "openai.yaml":
            yaml.safe_load(item.read_text(encoding="utf-8"))


def validate_index():
    tracked = subprocess.check_output(
        ["git", "ls-files", "--stage", "-z"], cwd=SKILLS.parent
    ).decode("utf-8")
    blocked = {".local", ".agents", ".codex", ".venv", "node_modules", "__pycache__", ".DS_Store",
               "openapi-credentials.json", "openapi-config.json", "问题定位记录.md"}
    for entry in tracked.split("\0"):
        if not entry:
            continue
        meta, name = entry.split("\t", 1)
        path = Path(name)
        if meta.startswith(("120000 ", "160000 ")):
            raise ValueError(f"Symlink or nested repository in the Git index: {name}")
        if blocked.intersection(path.parts) or path.name == ".env" or path.name.startswith(".env."):
            raise ValueError(f"Local file in the Git index: {name}")
        if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".pyc"}:
            raise ValueError(f"Remove this file from the Git index: {name}")


def main():
    try:
        collection = sources()
        validate_index()
        records = validate_sources(collection)
        for directory in collection.values():
            print(f"Checking  {directory.name}", flush=True)
            validate_entry(directory, records.get(directory.name))
    except (OSError, ValueError, SyntaxError, yaml.YAMLError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Validation passed for {len(collection)} skills, {len(records)} upstream sources, and the Git index.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
