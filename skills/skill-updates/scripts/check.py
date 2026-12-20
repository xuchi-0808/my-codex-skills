#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlencode


LINK = re.compile(
    r"^\|\s*\[([a-z0-9]+(?:-[a-z0-9]+)*)\]\(https://github\.com/([A-Za-z0-9-]+)/([\w.-]+)/tree/"
    r"([0-9a-fA-F]{40})(?:/([\w./-]+))?\)\s*\|"
)


def load_records(path):
    records = []
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\|\s*\[", line):
            continue
        match = LINK.match(line)
        if not match:
            raise ValueError(f"来源链接格式错误，检查第 {len(records) + 1} 条记录")
        name, owner, repo, baseline, subpath = match.groups()
        if repo in (".", "..") or (subpath and set(subpath.split("/")) & {"", ".", ".."}):
            raise ValueError(f"{name} 的来源路径无效")
        if name in seen:
            raise ValueError(f"{name} 在来源表中重复")
        seen.add(name)
        records.append((name, owner, repo, baseline.lower(), subpath))
    if not records:
        raise ValueError("来源表为空")
    return records


def latest_commit(owner, repo, subpath, revision=None):
    query = {"per_page": "1"}
    if subpath:
        query["path"] = subpath
    if revision:
        query["sha"] = revision
    endpoint = f"repos/{owner}/{repo}/commits?{urlencode(query)}"
    result = subprocess.run(
        ["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or f"gh 退出码 {result.returncode}"
        raise RuntimeError(detail)
    data = json.loads(result.stdout)
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        raise ValueError("提交记录为空或格式无效")
    latest = data[0].get("sha")
    if not isinstance(latest, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", latest):
        raise ValueError("提交记录中的 SHA 无效")
    return latest.lower()


def main():
    parser = argparse.ArgumentParser(description="只读检查 SOURCES.md 中固定的 GitHub 来源")
    parser.add_argument("--sources", type=Path, help="指定来源表的路径")
    parser.add_argument("names", nargs="*", help="只查指定名称，默认查全部")
    args = parser.parse_args()
    try:
        source_path = args.sources or Path(__file__).resolve().parents[3] / "SOURCES.md"
        records = load_records(source_path)
        if len(args.names) != len(set(args.names)):
            raise ValueError("请求名称重复")
        names = {record[0] for record in records}
        unknown = [name for name in args.names if name not in names]
        if unknown:
            raise ValueError(f"来源表中没有 {', '.join(unknown)}")
        selected = [record for record in records if not args.names or record[0] in args.names]
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    failed = False
    for name, owner, repo, baseline, subpath in selected:
        try:
            previous = latest_commit(owner, repo, subpath, baseline) if subpath else baseline
            latest = latest_commit(owner, repo, subpath)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            print(f"无法查询\t{name}\t{error}")
            failed = True
            continue
        if latest == previous:
            print(f"没有更新\t{name}")
        else:
            link = f"https://github.com/{owner}/{repo}/compare/{baseline}...{latest}"
            print(f"可能变动\t{name}\t{link}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
