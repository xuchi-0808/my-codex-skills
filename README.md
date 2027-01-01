# my-codex-skills

These are the Codex skills I use for diagrams, email, iPhone automation, Codex subagent settings, and tracking upstream updates. I keep my own skills alongside adaptations of other authors’ work. See [Sources and versions](SOURCES.md) for the original authors, licenses, exact revisions, and local changes, and [Unmodified third-party plugins](UNMODIFIED_PLUGINS.md) for official plugins I install directly without local changes.

I maintain this collection for personal use. I adopt upstream changes selectively and make no guarantees about support or compatibility with other environments.

## Included skills

| Skill | Origin and version | What it does | Requirements |
| --- | --- | --- | --- |
| [drawio-skill](skills/drawio-skill/SKILL.md) | [Agents365-ai · 2.1.0](SOURCES.md#drawio-skill) | Create editable architecture diagrams, flowcharts, and sequence diagrams. Check labels and connectors after export. | draw.io desktop and Python 3. Automatic layout also needs Graphviz. |
| [svg-tech-diagram](skills/svg-tech-diagram/SKILL.md) | Original | Draw editable SVG architecture, interconnect, and data flow diagrams or recreate them from screenshots. | `xmllint` and `rsvg-convert` (librsvg) for previews, plus a way to inspect PNGs. |
| [skill-updates](skills/skill-updates/SKILL.md) | Original | Compare pinned sources with upstream releases, tags, and commits to decide which changes to adopt. | Python 3 and an authenticated GitHub CLI (`gh`). |
| [imap-smtp-email](skills/imap-smtp-email/SKILL.md) | Adapted from [QClaw](SOURCES.md#imap-smtp-email) | Send email and attachments over SMTP and manage an IMAP inbox using local configuration. | Node.js and npm. Keep credentials outside the repository. |
| [codex-subagent-version](skills/codex-subagent-version/SKILL.md) | Original | Audit Codex subagent V1/V2 settings and threads; rebuild the active model catalog as all V1 or convert an existing V2 thread in place. | Python 3. The Magpie layout applies only when Magpie owns the Codex model catalog. |
| [mirroir](skills/mirroir/SKILL.md) | [jfarcand · 0.58.1](SOURCES.md#mirroir) | Drive a real iPhone through macOS iPhone Mirroring: read the screen, tap, drag, type, swipe, open apps, and replay saved skills. | macOS 15 or later with iPhone Mirroring connected; Node.js (`npx`) for the `mirroir-mcp` server; Screen Recording and Accessibility for the app that runs it. |

The installer links only directories under `skills/`. I track the [Zhihu tools](SOURCES.md#zhihu-tools) for reference only. The email skill comes from a local QClaw package without a verifiable public upstream, so the update checker skips it.

## Unmodified third-party plugins

[Unmodified third-party plugins](UNMODIFIED_PLUGINS.md) is the pointer list for a new machine. These plugins are installed and updated from their official upstream and are never copied into this repository. Once a plugin needs local adaptation, it moves out of that list and into the maintained skills above.

## Local setup

Clone the repository to a permanent location on macOS or Linux. Run these commands from the repository root with Python 3.9 or later. Review each skill’s file access, commands, and data destinations before installing it.

| Task | Command |
| --- | --- |
| Preview symlinks without making changes | `python3 scripts/install.py` |
| Install one skill | `python3 scripts/install.py --apply drawio-skill` |
| Install all included skills | `python3 scripts/install.py --apply` |
| Check sources, versions, directories, metadata, script syntax, and the Git index offline (requires PyYAML) | `python3 scripts/validate.py` |

The installer creates symlinks in `~/.agents/skills/`. It also recognizes links in `$CODEX_HOME/skills/`, which defaults to `~/.codex/skills/`. It reuses a single link to the same source. If a name conflicts with an existing directory, a broken link, a different target, or a duplicate installation, the installer stops before making any changes.

To migrate an existing installation, compare it with the repository copy and back it up outside both skill directories. To roll back, verify the link target, remove only the symlink pointing here, and restore the backup. Leave the source directory intact.

**Symlinks follow your working tree.** You can edit an installed skill in place. Switching branches or making uncommitted edits can change what Codex loads. If a conversation still shows an older version, check the skill list in a new conversation. See [Codex skills](https://developers.openai.com/codex/skills/) for discovery details.

## Checking upstream changes

Try asking Codex, “Use `$skill-updates` to check what changed in drawio-skill and recommend which changes to adopt.”

Alternatively, run `python3 skills/skill-updates/scripts/check.py` to check all GitHub sources in [SOURCES.md](SOURCES.md). Append one or more names to narrow the check. The command reports pinned revisions, update candidates, and comparison links. It leaves local files untouched and never downloads or runs upstream scripts.

The checker reports default branch activity separately from releases. Two commits can declare the same version. For a pinned subdirectory, only changes to that directory count. Before upgrading, compare both upstream changes and local edits against the same pinned commit. Preserve local adjustments and attribution, then update the pin after adopting and verifying the new version.

## Maintenance and history

I develop and use these skills on `dev`. After validation, I merge changes into the default branch, `main`, through [pull requests](https://github.com/xuchi-0808/my-codex-skills/pulls?q=is%3Apr+base%3Amain+head%3Adev+sort%3Aupdated-desc). Each PR explains the motivation, impact, and checks performed. Public documentation and GitHub updates are in English. Individual skills may use other languages.

- Keep each skill in `skills/<name>/` and describe when and how to use it in `SKILL.md`.
- Do not import third-party projects that I only use unmodified. List their official repository in [UNMODIFIED_PLUGINS.md](UNMODIFIED_PLUGINS.md) instead.
- For third-party work, record the repository, directory, exact commit, and license. Keep required scripts, templates, credits, and license files. If redistribution rights are unclear, link to the source only.
- Commit upstream imports separately from local changes so they are easy to compare or revert. Each component retains its own licensing terms. There is no blanket license for the collection.
- Keep account settings, credentials, private materials, and runtime artifacts out of the repository.
