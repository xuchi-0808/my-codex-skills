#!/usr/bin/env python3
"""Flip one Codex thread's recorded multi-agent version from V2 to V1 in place.

Codex keeps a thread's version in its rollout JSONL: every turn_context has
payload.multi_agent_version, and a compacted item may carry
payload.resume_metadata.multi_agent_version. Rewriting lines with json.dumps
would change their length and break the byte offsets stored for paginated
histories, so only the value byte of an exact '"multi_agent_version":"v2"'
occurrence is replaced with "v1".

  python3 thread_v2_to_v1.py <rollout.jsonl> [--backup-dir DIR] [--dry-run]

Restart the Codex app after the rewrite: the running app-server keeps the
already-loaded thread (and its old version) in memory.
"""

import argparse
import json
import os
import shutil
import time
from pathlib import Path

NEEDLE = b'"multi_agent_version":"v2"'


def fail(message):
    raise SystemExit(f"error: {message}")


def check_line(index, line):
    obj = json.loads(line)
    kind = obj.get("type")
    if kind == "turn_context":
        if obj.get("payload", {}).get("multi_agent_version") != "v2":
            fail(f"line {index}: turn_context has an unexpected multi_agent_version")
    elif kind == "compacted":
        metadata = obj.get("payload", {}).get("resume_metadata") or {}
        if metadata.get("multi_agent_version") != "v2":
            fail(f"line {index}: compacted resume_metadata has an unexpected multi_agent_version")
    else:
        fail(f"line {index}: unexpected item type {kind!r} contains {NEEDLE!r}")
    count = line.count(NEEDLE)
    if count != 1:
        fail(f"line {index}: expected one {NEEDLE!r}, found {count}")


def main():
    parser = argparse.ArgumentParser(
        description="Rewrite a Codex thread rollout from multi-agent V2 to V1 in place."
    )
    parser.add_argument("rollout", help="path to sessions/YYYY/MM/DD/rollout-*-<thread id>.jsonl")
    parser.add_argument(
        "--backup-dir",
        default=str(Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "backups"),
        help="where to keep the pre-edit copy (default: <CODEX_HOME>/backups)",
    )
    parser.add_argument("--dry-run", action="store_true", help="check and report without writing")
    args = parser.parse_args()

    rollout = Path(args.rollout).expanduser()
    if not rollout.is_file():
        fail(f"missing rollout: {rollout}")
    data = rollout.read_bytes()
    lines = data.splitlines(keepends=True)
    positions = []
    offset = 0
    targets = 0
    for index, line in enumerate(lines):
        if NEEDLE in line:
            check_line(index, line)
            positions.append(offset + line.index(NEEDLE) + len(NEEDLE) - 2)
            targets += 1
        offset += len(line)

    if targets == 0:
        print(f"{rollout}: no v2 multi_agent_version fields found; nothing to do")
        return
    for position in positions:
        if data[position : position + 1] != b"2":
            fail(f"unexpected byte at offset {position}")

    print(f"{rollout}: {targets} v2 field(s) to rewrite ({len(lines)} lines, {len(data)} bytes)")
    if args.dry_run:
        print("dry run: nothing written")
        return

    backup_dir = Path(args.backup_dir).expanduser()
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = backup_dir / f"{rollout.name}.bak-{stamp}-v2"
    shutil.copy2(rollout, backup)

    with open(rollout, "r+b") as handle:
        for position in positions:
            handle.seek(position)
            handle.write(b"1")
        handle.flush()
        os.fsync(handle.fileno())

    after = rollout.read_bytes()
    if len(after) != len(data):
        fail("file size changed; restore from backup")
    lines_after = after.splitlines(keepends=True)
    if len(lines_after) != len(lines):
        fail("line count changed; restore from backup")
    remaining = after.count(b'"multi_agent_version":"v2"')
    if remaining:
        fail(f"{remaining} v2 value(s) remain; restore from backup")
    versions = set()
    for line in lines_after:
        obj = json.loads(line)
        kind = obj.get("type")
        if kind == "turn_context":
            versions.add(obj["payload"].get("multi_agent_version"))
        elif kind == "compacted":
            metadata = obj.get("payload", {}).get("resume_metadata") or {}
            if metadata.get("multi_agent_version"):
                versions.add(metadata["multi_agent_version"])
    print(f"rewrote {targets} value byte(s); versions now: {sorted(str(v) for v in versions)}")
    print(f"backup: {backup}")
    print("restart the Codex app (do not send a message in this thread first) so it reloads the thread from disk")


if __name__ == "__main__":
    main()
