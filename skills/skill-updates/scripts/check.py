#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, urlencode

from upstreams import load_records


def github(endpoint, *, paginate=False):
    command = ["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint]
    if paginate:
        command.extend(["--paginate", "--slurp"])
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"gh 退出码 {result.returncode}")
    return json.loads(result.stdout)


def latest_commit(project, subpath="", revision=None):
    query = {"per_page": "1"}
    if subpath:
        query["path"] = subpath
    if revision:
        query["sha"] = revision
    data = github(f"repos/{project}/commits?{urlencode(query)}")
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        raise ValueError("提交记录为空或格式无效")
    latest = data[0].get("sha")
    if not isinstance(latest, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", latest):
        raise ValueError("提交记录中的 SHA 无效")
    return latest.lower()


def version_key(tag):
    match = re.fullmatch(r"v?([0-9]+)\.([0-9]+)\.([0-9]+)", tag)
    return tuple(map(int, match.groups())) if match else ()


def published_version(source):
    base = f"repos/{source.project}"
    if source.channel == "Release":
        release = github(f"{base}/releases/latest")
        if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
            raise ValueError("未取得正式发布")
        tag = release.get("tag_name")
        if not isinstance(tag, str) or not tag:
            raise ValueError("发布标签无效")
        link = f"releases/tag/{quote(tag, safe='')}"
    else:
        pages = github(f"{base}/tags?per_page=100", paginate=True)
        if not isinstance(pages, list) or not all(isinstance(page, list) for page in pages):
            raise ValueError("标签列表格式无效")
        tags = []
        for page in pages:
            for item in page:
                if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                    raise ValueError("标签名称无效")
                tags.append(item["name"])
        tag = max(tags, key=version_key, default="")
        if not version_key(tag):
            raise ValueError("未找到稳定版本标签（例如 v1.2.3）")
        link = f"tree/{tag}"
    revision = latest_commit(source.project, revision=f"refs/tags/{tag}")
    return tag, revision, f"https://github.com/{source.project}/{link}"


def check(source):
    def relevant(revision):
        if source.subpath:
            return latest_commit(source.project, source.subpath, revision)
        return revision or latest_commit(source.project)

    def compare(revision):
        return f"https://github.com/{source.project}/compare/{source.baseline}..{revision}"

    print(f"{source.name}（{source.mode}）\t{source.project}\t{source.version} @ {source.baseline[:12]}")
    previous = relevant(source.baseline)
    latest = relevant(None)
    published = previous
    if source.channel != "Commit":
        tag, revision, url = published_version(source)
        published = previous if revision == source.baseline else relevant(revision)
        print(f"  {source.channel} {tag} @ {revision[:12]}\t{url}")
        if published != previous:
            current, candidate = version_key(source.version), version_key(tag)
            label = "发布差异"
            if current and candidate:
                if candidate > current:
                    label = "更新候选"
                elif candidate == current:
                    label = "同版本不同提交"
                else:
                    label = "低于当前版本"
            print(f"  {label}\t{compare(revision)}")
    if latest not in (previous, published):
        print(f"  默认分支变动（非发布依据）\t{compare(latest)}")
    if previous == latest == published:
        print("  没有更新")


def main():
    parser = argparse.ArgumentParser(description="只读检查 SOURCES.md 中固定的 GitHub 来源")
    parser.add_argument("--sources", type=Path, help="指定来源表的路径")
    parser.add_argument("names", nargs="*", help="只查指定名称，默认查全部")
    args = parser.parse_args()
    try:
        source_path = args.sources or Path(__file__).resolve().parents[3] / "SOURCES.md"
        records = load_records(source_path, allow_legacy=args.sources is not None)
        if len(args.names) != len(set(args.names)):
            raise ValueError("请求名称重复")
        unknown = [name for name in args.names if name not in records]
        if unknown:
            raise ValueError(f"来源表中没有 {', '.join(unknown)}")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    failed = False
    for name in args.names or records:
        try:
            check(records[name])
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            print(f"无法查询\t{name}\t{error}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
