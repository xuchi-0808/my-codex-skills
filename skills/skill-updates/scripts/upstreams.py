import re
from dataclasses import dataclass


LINK = re.compile(
    r"\[([a-z0-9]+(?:-[a-z0-9]+)*)\]\((https://github\.com/([A-Za-z0-9-]+/[\w.-]+)/tree/"
    r"([0-9a-fA-F]{40})(?:/([\w./-]+))?)\)"
)
INCLUDED = "Included"
REFERENCE_ONLY = "Reference only"
UNVERSIONED = "Unversioned"


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    project: str
    baseline: str
    subpath: str
    author: str
    version: str
    license: str
    mode: str
    channel: str


def load_records(path, *, allow_legacy=False):
    records = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("|"):
            continue
        fields = [cell.strip() for cell in line.rstrip().strip("|").split("|")]
        if fields[0].split()[:1] == ["Skill"] or re.fullmatch(r":?-{3,}:?", fields[0]):
            continue
        match = LINK.fullmatch(fields[0])
        if not match:
            raise ValueError(f"{path}:{number}: expected a GitHub tree link with a full commit SHA")
        name, url, project, baseline, subpath = match.groups()
        if project.split("/")[1] in (".", "..") or (subpath and set(subpath.split("/")) & {"", ".", ".."}):
            raise ValueError(f"{name}: invalid source path")
        if name in records:
            raise ValueError(f"{name}: duplicate source entry")
        if allow_legacy and len(fields) == 3:
            details = ("", "commit only", "", "Legacy", "Commit")
        else:
            if len(fields) != 6 or not all(fields):
                raise ValueError(f"{name}: expected source, author, version, license, mode, and channel")
            if allow_legacy:
                # Only explicit --sources files may use the former table labels.
                fields[4] = {"仓内维护": INCLUDED, "仅记录来源": REFERENCE_ONLY}.get(fields[4], fields[4])
                if fields[2] == "未标版":
                    fields[2] = UNVERSIONED
            if fields[4] not in (INCLUDED, REFERENCE_ONLY):
                raise ValueError(f"{name}: invalid mode {fields[4]!r}")
            if fields[5] not in ("Release", "Tag", "Commit"):
                raise ValueError(f"{name}: invalid update channel {fields[5]!r}")
            details = fields[1:]
        records[name] = Source(name, url, project, baseline.lower(), subpath or "", *details)
    if not records:
        raise ValueError("The sources table is empty")
    return records
