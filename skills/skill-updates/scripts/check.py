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
        raise RuntimeError(result.stderr.strip() or f"gh exited with code {result.returncode}")
    return json.loads(result.stdout)


def latest_commit(project, subpath="", revision=None):
    query = {"per_page": "1"}
    if subpath:
        query["path"] = subpath
    if revision:
        query["sha"] = revision
    data = github(f"repos/{project}/commits?{urlencode(query)}")
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        raise ValueError("Commit history is empty or malformed")
    latest = data[0].get("sha")
    if not isinstance(latest, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", latest):
        raise ValueError("Invalid SHA in commit history")
    return latest.lower()


def version_key(tag):
    match = re.fullmatch(r"v?([0-9]+)\.([0-9]+)\.([0-9]+)", tag)
    return tuple(map(int, match.groups())) if match else ()


def published_version(source):
    base = f"repos/{source.project}"
    if source.channel == "Release":
        release = github(f"{base}/releases/latest")
        if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
            raise ValueError("No stable release available")
        tag = release.get("tag_name")
        if not isinstance(tag, str) or not tag:
            raise ValueError("Invalid release tag")
        link = f"releases/tag/{quote(tag, safe='')}"
    else:
        pages = github(f"{base}/tags?per_page=100", paginate=True)
        if not isinstance(pages, list) or not all(isinstance(page, list) for page in pages):
            raise ValueError("Malformed tag list")
        tags = []
        for page in pages:
            for item in page:
                if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                    raise ValueError("Invalid tag name")
                tags.append(item["name"])
        tag = max(tags, key=version_key, default="")
        if not version_key(tag):
            raise ValueError("No stable version tag found (e.g. v1.2.3)")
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

    print(f"{source.name} ({source.mode})\t{source.project}\t{source.version} @ {source.baseline[:12]}")
    previous = relevant(source.baseline)
    latest = relevant(None)
    published = previous
    if source.channel != "Commit":
        tag, revision, url = published_version(source)
        published = previous if revision == source.baseline else relevant(revision)
        print(f"  {source.channel} {tag} @ {revision[:12]}\t{url}")
        if published != previous:
            current, candidate = version_key(source.version), version_key(tag)
            label = "published revision differs"
            if current and candidate:
                if candidate > current:
                    label = "update candidate"
                elif candidate == current:
                    label = "same version, different commit"
                else:
                    label = "older than current version"
            print(f"  {label}\t{compare(revision)}")
    if latest not in (previous, published):
        print(f"  default branch changes\t{compare(latest)}")
    if previous == latest == published:
        print("  no changes detected")


def main():
    parser = argparse.ArgumentParser(description="Read-only check of the GitHub sources pinned in SOURCES.md")
    parser.add_argument("--sources", type=Path, help="Path to the sources table")
    parser.add_argument("names", nargs="*", help="Names to check (default is all)")
    args = parser.parse_args()
    try:
        source_path = args.sources or Path(__file__).resolve().parents[3] / "SOURCES.md"
        records = load_records(source_path, allow_legacy=args.sources is not None)
        if len(args.names) != len(set(args.names)):
            raise ValueError("Duplicate names requested")
        unknown = [name for name in args.names if name not in records]
        if unknown:
            raise ValueError(f"Names not found in the sources table: {', '.join(unknown)}")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    failed = False
    for name in args.names or records:
        try:
            check(records[name])
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            print(f"query failed\t{name}\t{error}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
