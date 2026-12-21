# my-codex-skills

这是我自己用的 Codex Skills 集合。有些是为自己的工作流程写的，有些来自其他作者，我会按需要修改。这里保留我实际使用的版本，上游有值得采用的变化时再合入。

**本仓库不声明全部内容为原创。** 第三方内容保留各自的署名与许可，具体版本和改动见 [SOURCES.md](SOURCES.md)。收录的第三方 Skill 会跟踪上游，按需升级，不自动同步每次发布。这里不承诺适配其他环境或提供支持。

## 仓内维护

| Skill | 来源与版本 | 适合做什么 | 运行条件 |
| --- | --- | --- | --- |
| [drawio-skill](skills/drawio-skill/SKILL.md) | [Agents365-ai · 2.1.0](SOURCES.md#drawio-skill) | 画可编辑的架构图、流程图和时序图，导出后检查文字与连线 | draw.io 桌面版、Python 3。自动布局另需 Graphviz |
| [svg-tech-diagram](skills/svg-tech-diagram/SKILL.md) | 自编 | 绘制可编辑的 SVG 架构图、互联拓扑图和数据流图，也可按截图重绘 | 预览需要 `xmllint` 和 `rsvg-convert`（librsvg），视觉自检需要查看 PNG |
| [skill-updates](skills/skill-updates/SKILL.md) | 自编 | 检查已登记的上游发布、版本标签和提交，评估哪些变化值得合入 | Python 3 和已登录的 GitHub CLI |
| [imap-smtp-email](skills/imap-smtp-email/SKILL.md) | 自编（QClaw 本地包改造） | 通过本地用户配置发送邮件和附件，查询及管理 IMAP 收件箱 | Node.js、npm；凭据放在用户配置目录，不进入仓库 |

知乎的文章同步与图片上传工具只在[来源表](SOURCES.md#知乎工具)登记和跟踪，不随本仓安装。安装脚本只链接 `skills/` 下的目录。

`imap-smtp-email` 的底层脚本基于旧 QClaw 本地安装包改造，来源与本地改动见 [SOURCES.md](SOURCES.md#imap-smtp-email)。它没有可固定的公开上游，因此不列入外部更新跟踪。

## 变更记录

日常修改和试用都在 `dev` 上进行。验证通过后，直接将 Pull Request（PR）合入默认分支 `main`。提交信息和 PR 使用英文，Skill 内容不限语言。可以在 [PR 列表](https://github.com/xuchi-0808/my-codex-skills/pulls?q=is%3Apr+base%3Amain+head%3Adev+sort%3Aupdated-desc) 查看每次为什么改、用法有什么变化，以及实际验证了什么。

通过软链接安装的 Skill 会跟随本地工作目录。切换分支或编辑文件后，本机使用的内容也会随之变化。

## 在本机使用

在 macOS 或 Linux 上克隆仓库，放在以后会保留的位置。以下命令都在仓库根目录执行，使用 Python 3.9 或以上版本。

| 操作 | 命令 |
| --- | --- |
| 预览将创建的链接 | `python3 scripts/install.py` |
| 只安装一项 | `python3 scripts/install.py --apply drawio-skill` |
| 安装全部仓内 Skill | `python3 scripts/install.py --apply` |
| 离线核对来源与版本、目录、元数据、脚本语法和 Git 索引 | `python3 scripts/validate.py`，需要 PyYAML |

脚本把每个 Skill 链接到 `~/.agents/skills/`，同时识别已有的 `$CODEX_HOME/skills/` 链接。未设 `CODEX_HOME` 时使用 `~/.codex/skills/`。已有链接指向同一份源码时会复用。遇到同名目录、断链或其他目标时，整批停在预览阶段。

旧安装迁移前，先核对差异并把原目录备份到两个发现目录之外。需要回退时，核对链接目标，只移除指向本仓库的链接，再将备份放回原位。不要删除链接指向的源码目录。

修改仓内文件后无需重新复制。若当前对话仍显示旧内容，可以新开对话检查 Skill 列表。更多加载规则见 [Codex Skills 文档](https://developers.openai.com/codex/skills/)。

## 检查上游

在 Codex 里可以直接说「用 `$skill-updates` 看看 drawio-skill 最近改了什么，哪些值得合进来」。

也可以运行 `python3 skills/skill-updates/scripts/check.py` 检查所有已登记来源，末尾可加一个或多个名称。脚本按[来源表](SOURCES.md)读取 GitHub 的正式发布、标签和提交，列出当前基线、候选版本和差异链接。检查不会下载执行上游脚本、改动版本或覆盖本机文件。

正式发布和默认分支的改动分开看。上游有新提交不代表已经发版；版本号相同也可能对应不同源码。只跟踪某个子目录时，忽略其他目录的提交。选定更新后，从原固定提交分别比较上游差异与本地修改，保留定制和署名，验证通过再更新基线。

## 收录与修改

- 自编 Skill 放在 `skills/<name>/`，用 `SKILL.md` 描述触发条件和用法。
- 引入第三方内容时记录原始仓库、目录、确切提交和许可。保留源码所需的脚本、模板、署名与许可文件。授权范围不清楚时只留来源链接。
- 本地改动与上游原版分开提交，方便以后比较或回退。仓库没有统一授予所有内容同一种许可。
- 账号配置、凭据、内部资料和运行产物留在仓外。安装一个新 Skill 前，先检查它会读取什么、执行什么、向哪里发送数据。
