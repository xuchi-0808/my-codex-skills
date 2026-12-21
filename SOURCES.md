# Skill 来源与版本

第一列链接到上游的**确切提交和目录**。版本号取自该提交的 `SKILL.md`，不是本仓的版本号，也不一定对应同名发布标签。没有版本号时写「未标版」，以提交号定位。只有核验并采用新版本后才移动基线。

| Skill 与固定源码 | 上游署名 | 声明版本 | 许可 | 收录方式 | 更新渠道 |
| --- | --- | --- | --- | --- | --- |
| [drawio-skill](https://github.com/Agents365-ai/drawio-skill/tree/2ee141e0ff183ce76dc405370aeb142c6961aa45/skills/drawio-skill) | Agents365-ai | 2.1.0 | MIT | 仓内维护 | Release |
| [zhihu-mediacloud-uploader](https://github.com/zhihu/zhihu-mediacloud-uploader/tree/9c3cd9e8fd2ec959272285ae9e31ae2cea90481c) | zhihu | 0.2.0 | MIT（入口声明） | 仅记录来源 | Tag |
| [zhihu-sync](https://github.com/zhihu/ZhihuSync/tree/420a19d305e67960ad1c4eaca651e5aca406f370) | zhihu | 0.1.12 | MIT（入口声明） | 仅记录来源 | Commit |

「仓内维护」指本仓包含可安装的副本；「仅记录来源」只跟踪核对过的外部版本，不代表本仓已安装或分发。所有项目都检查默认分支。另按渠道检查 GitHub 最新正式发布（Release）或最高的稳定三段数字标签（Tag，如 `v1.2.3`）。Commit 只看提交，不推断发布版本。

## drawio-skill

[Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill) 的 [v2.1.0 发布版](https://github.com/Agents365-ai/drawio-skill/releases/tag/v2.1.0) 指向 `719fd36`。本仓采用的是之后的 `2ee141e`，仍声明 2.1.0，但[比发布版多两份文档改动](https://github.com/Agents365-ai/drawio-skill/compare/719fd3663b7ec702e2ff969231f42e167c3d556b...2ee141e0ff183ce76dc405370aeb142c6961aa45)。升级时从表中固定的提交比较 [后续发布](https://github.com/Agents365-ai/drawio-skill/releases)，只取 `skills/drawio-skill/` 和必要的许可材料。

本地改动集中在 `SKILL.md`：标明出处，将上游版本保留在 `metadata.version`，移除 Codex 校验器不接受的四个顶层字段，并要求打开预览图检查、修正后复查。单独分发时保留以下署名和三份许可正文：

- [主项目 MIT 许可](skills/drawio-skill/LICENSE) 来自同一提交的仓库根目录。
- [图形索引及署名](skills/drawio-skill/data/SHAPE-INDEX-NOTICE.md)、形状检索脚本和 Mermaid 参考资料涉及 [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp)，随附 [Apache-2.0 许可](skills/drawio-skill/data/LICENSE-drawio-mcp)。
- [图标名称清单](skills/drawio-skill/data/lobe-icons.json) 对应 [Lobe Icons v1.91.0](https://github.com/lobehub/lobe-icons/tree/v1.91.0)，随附 [MIT 许可](skills/drawio-skill/data/LICENSE-lobe-icons)。仓内没有打包其图标文件。

## imap-smtp-email

本项未列入上表，因为没有可公开核验的上游仓库与固定提交。底层 `scripts/smtp.js`、`scripts/imap.js` 和依赖清单来自本机 QClaw 安装的 `imap-smtp-email` 包；迁移时记录的本地元数据为 `_meta.json` version `0.0.9`、`package.json` version `1.1.0`、author `QClaw`、license `MIT`，未随包提供独立许可正文。

本仓维护的 Codex 版本移除了 QClaw 凭证服务依赖，并把配置改为从 `IMAP_SMTP_EMAIL_CONFIG` 或用户配置目录加载。真实账号、授权码和文件访问范围只保存在仓外，仓库仅保留 [配置模板](skills/imap-smtp-email/config.example.env) 和 [来源说明](skills/imap-smtp-email/NOTICE.md)。

## 知乎工具

- [zhihu/zhihu-mediacloud-uploader](https://github.com/zhihu/zhihu-mediacloud-uploader) 的 [v0.2.0 标签](https://github.com/zhihu/zhihu-mediacloud-uploader/tree/v0.2.0) 对应表中提交，跟踪[版本标签](https://github.com/zhihu/zhihu-mediacloud-uploader/tags)。
- [zhihu/ZhihuSync](https://github.com/zhihu/ZhihuSync) 的 0.1.12 来自 [入口元数据](https://github.com/zhihu/ZhihuSync/blob/420a19d305e67960ad1c4eaca651e5aca406f370/SKILL.md)，跟踪[默认分支提交](https://github.com/zhihu/ZhihuSync/commits/main/)。

两个固定版本均在 `SKILL.md` 中声明 MIT，未随附完整的许可文件。这里只保留来源，没有本地补丁。两个项目分别核对，图片上传、账号授权及运行依赖由原项目管理。
