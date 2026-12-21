import re
from dataclasses import dataclass


LINK = re.compile(
    r"\[([a-z0-9]+(?:-[a-z0-9]+)*)\]\((https://github\.com/([A-Za-z0-9-]+/[\w.-]+)/tree/"
    r"([0-9a-fA-F]{40})(?:/([\w./-]+))?)\)"
)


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
            raise ValueError(f"{path}:{number} 来源链接需指向 GitHub 完整提交号和目录")
        name, url, project, baseline, subpath = match.groups()
        if project.split("/")[1] in (".", "..") or (subpath and set(subpath.split("/")) & {"", ".", ".."}):
            raise ValueError(f"{name} 的来源路径无效")
        if name in records:
            raise ValueError(f"{name} 在来源表中重复")
        if allow_legacy and len(fields) == 3:
            details = ("", "旧表仅按提交检查", "", "旧表", "Commit")
        else:
            if len(fields) != 6 or not all(fields):
                raise ValueError(f"{name} 需填写来源、署名、版本、许可、收录方式和更新渠道")
            if fields[4] not in ("仓内维护", "仅记录来源"):
                raise ValueError(f"{name} 收录方式无效：{fields[4]}")
            if fields[5] not in ("Release", "Tag", "Commit"):
                raise ValueError(f"{name} 更新渠道无效：{fields[5]}")
            details = fields[1:]
        records[name] = Source(name, url, project, baseline.lower(), subpath or "", *details)
    if not records:
        raise ValueError("来源表为空")
    return records
