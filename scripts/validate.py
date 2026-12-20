#!/usr/bin/env python3
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

from install import SKILLS, sources

try:
    import yaml
except ImportError:
    sys.exit("校验需要 PyYAML，请使用已有 PyYAML 的 Python 3 环境。")


def validate_entry(directory):
    text = (directory / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"\A---\n(.+?)\n---\n", text, re.DOTALL)
    if not header or not text[header.end():].strip():
        raise ValueError("需要 YAML 头部和正文")
    metadata = yaml.safe_load(header.group(1))
    if not isinstance(metadata, dict) or metadata.get("name") != directory.name:
        raise ValueError("name 必须与目录名相同")
    description = metadata.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        raise ValueError("description 需为 1 到 1024 个字符")
    if description.strip().startswith("[TODO:") or re.search(r"[<>]", description):
        raise ValueError("description 仍含占位符或尖括号")
    for item in directory.rglob("*"):
        if item.is_symlink():
            raise ValueError(f"包内含软链接 {item.relative_to(directory)}")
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
            raise ValueError(f"索引含软链接或嵌套仓库 {name}")
        if blocked.intersection(path.parts) or path.name == ".env" or path.name.startswith(".env."):
            raise ValueError(f"索引含本机文件 {name}")
        if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".pyc"}:
            raise ValueError(f"索引含需要移除的文件 {name}")


def main():
    try:
        collection = sources()
        validate_index()
        for directory in collection.values():
            print(f"检查  {directory.name}", flush=True)
            validate_entry(directory)
    except (OSError, ValueError, SyntaxError, yaml.YAMLError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{len(collection)} 项通过，Git 索引检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
