# Skill sources and versions

Each link in the first column pins an **exact upstream commit and directory**. The version comes from `SKILL.md` at that commit. A release tag with the same version can point to different code. If the skill declares no version, use `Unversioned` and identify the source by commit. Move a pin only after adopting and verifying the new version.

| Skill (pinned source) | Upstream author | Declared version | License | Mode | Update channel |
| --- | --- | --- | --- | --- | --- |
| [drawio-skill](https://github.com/Agents365-ai/drawio-skill/tree/2ee141e0ff183ce76dc405370aeb142c6961aa45/skills/drawio-skill) | Agents365-ai | 2.1.0 | MIT | Included | Release |
| [zhihu-mediacloud-uploader](https://github.com/zhihu/zhihu-mediacloud-uploader/tree/9c3cd9e8fd2ec959272285ae9e31ae2cea90481c) | zhihu | 0.2.0 | MIT (declared in SKILL.md) | Reference only | Tag |
| [zhihu-sync](https://github.com/zhihu/ZhihuSync/tree/420a19d305e67960ad1c4eaca651e5aca406f370) | zhihu | 0.1.12 | MIT (declared in SKILL.md) | Reference only | Commit |
| [mirroir](https://github.com/jfarcand/mirroir-mcp/tree/36e1e176af4e20692c212c2936387983c32c729e/Sources/mirroir-mcp) | jfarcand | 0.58.1 | Apache-2.0 | Included | Release |

`Included` means the repository ships an installable copy. For a `Reference only` entry, the repository tracks the external version without distributing or installing it.

Plugins installed directly from their official distributions and kept unmodified are intentionally absent from this table. They live in [UNMODIFIED_PLUGINS.md](UNMODIFIED_PLUGINS.md), have no local revision pin, and are not checked by `skill-updates`.

The update checker looks at each project’s default branch. The update channel determines what else it checks.

- **Release** checks the latest stable GitHub release.
- **Tag** checks the highest stable three-part numeric tag, such as `v1.2.3`.
- **Commit** tracks default branch commits alone, without inferring a release version.

## drawio-skill

[Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill) tagged [v2.1.0](https://github.com/Agents365-ai/drawio-skill/releases/tag/v2.1.0) at `719fd36`. The pinned commit `2ee141e` still declares 2.1.0 and includes [changes to two documentation files](https://github.com/Agents365-ai/drawio-skill/compare/719fd3663b7ec702e2ff969231f42e167c3d556b...2ee141e0ff183ce76dc405370aeb142c6961aa45) made after the release. Compare [later releases](https://github.com/Agents365-ai/drawio-skill/releases) against the pinned commit. Import only `skills/drawio-skill/` and the required license materials.

The local `SKILL.md` credits the source, preserves the upstream version in `metadata.version`, and removes four top-level fields that the Codex validator rejects. It also requires visual inspection of the rendered preview after export and again after any fixes.

Keep these credits and all three license texts when distributing the skill separately.

- The [project MIT license](skills/drawio-skill/LICENSE) comes from the upstream repository root at the pinned commit.
- The [shape index and attribution](skills/drawio-skill/data/SHAPE-INDEX-NOTICE.md), shape search script, and Mermaid reference material include work from [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp). The [Apache-2.0 license](skills/drawio-skill/data/LICENSE-drawio-mcp) is included.
- The [icon name list](skills/drawio-skill/data/lobe-icons.json) corresponds to [Lobe Icons v1.91.0](https://github.com/lobehub/lobe-icons/tree/v1.91.0). This repository includes the [MIT license](skills/drawio-skill/data/LICENSE-lobe-icons) and omits the icon files.

## imap-smtp-email

The SMTP and IMAP scripts (`scripts/smtp.js` and `scripts/imap.js`) and dependency manifest came from a locally installed QClaw package. No public repository and commit could be verified, so this skill is outside the update table.

At migration, `_meta.json` reported version `0.0.9`. The package’s `package.json` listed version `1.1.0`, author `QClaw`, and license `MIT`. The package contained no separate license text.

The Codex adaptation removes the dependency on QClaw’s credential service. It loads settings from the file specified by `IMAP_SMTP_EMAIL_CONFIG` or from the user configuration directory. Real account settings, credentials, and file access rules stay outside the repository. See the [configuration template](skills/imap-smtp-email/config.example.env) and [source notice](skills/imap-smtp-email/NOTICE.md).

## Zhihu tools

- [zhihu/zhihu-mediacloud-uploader](https://github.com/zhihu/zhihu-mediacloud-uploader) tagged the pinned commit as [v0.2.0](https://github.com/zhihu/zhihu-mediacloud-uploader/tree/v0.2.0). The checker follows [version tags](https://github.com/zhihu/zhihu-mediacloud-uploader/tags).
- [zhihu/ZhihuSync](https://github.com/zhihu/ZhihuSync) declares version 0.1.12 in its [skill metadata](https://github.com/zhihu/ZhihuSync/blob/420a19d305e67960ad1c4eaca651e5aca406f370/SKILL.md). The checker follows [default branch commits](https://github.com/zhihu/ZhihuSync/commits/main/).

Both pinned versions declare MIT in `SKILL.md` and lack a complete license file. This repository tracks the two projects independently and carries no copies or local patches. Each upstream project manages its own uploads, account authorization, and runtime dependencies.

## mirroir

[jfarcand/mirroir-mcp](https://github.com/jfarcand/mirroir-mcp) published [v0.58.1](https://github.com/jfarcand/mirroir-mcp/releases/tag/v0.58.1) at `36e1e17`. The skill is not a static file in the repository: `mirroir-mcp skill` prints the operating manual defined in [OperatingManual.swift](https://github.com/jfarcand/mirroir-mcp/blob/36e1e176af4e20692c212c2936387983c32c729e/Sources/mirroir-mcp/OperatingManual.swift), and `mirroir-mcp skill --install` writes it into the Claude Code, Codex, and OpenClaw skill directories. This repository copies the Codex form printed by the 0.58.1 binary. The upstream project also ships a `--portable` variant with Agent Skills front matter only.

The MCP server is installed separately with `codex mcp add mirroir -- npx -y mirroir-mcp@0.58.1` and is not bundled here. Local changes are limited to metadata, attribution, and formatting: `license`, `metadata.author`, and `metadata.version` were added to the front matter, the body starts with a link to the pinned source, one bare URL became an angle-bracket link, and a blank line was added before the numbered list for markdownlint. The wording is unchanged. The upstream Apache-2.0 license is included as `LICENSE`.
