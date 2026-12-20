# my-codex-skills

这是我自己用的 Codex Skills 集合。有些是为自己的工作流程写的，有些来自其他作者，我会按需要修改。这里保留我实际使用的版本，上游有值得采用的变化时再合入。

**本仓库不声明全部内容为原创。** 第三方内容保留各自的署名与许可，具体版本和改动见 [SOURCES.md](SOURCES.md)。这里不承诺持续同步上游、适配其他环境或提供支持。

## 仓内维护

| Skill | 适合做什么 | 运行条件 |
| --- | --- | --- |
| [drawio-skill](skills/drawio-skill/SKILL.md) | 画可编辑的架构图、流程图和时序图，导出后检查文字与连线 | draw.io 桌面版、Python 3。自动布局另需 Graphviz |
| [svg-tech-diagram](skills/svg-tech-diagram/SKILL.md)（自编） | 绘制可编辑的 SVG 架构图、互联拓扑图和数据流图，也可按截图重绘 | 预览需要 `xmllint` 和 `rsvg-convert`（librsvg），视觉自检需要查看 PNG |
| [skill-updates](skills/skill-updates/SKILL.md) | 比较已登记的 GitHub 来源，找出值得合入的改动 | Python 3 和已登录的 GitHub CLI |

知乎文章同步和图片上传工具只在[来源表](SOURCES.md)中记录版本。安装脚本只链接 `skills/` 下的目录。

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
| 检查目录、元数据、脚本语法和 Git 索引 | `python3 scripts/validate.py`，需要 PyYAML |

脚本把每个 Skill 链接到 `~/.agents/skills/`，同时识别已有的 `$CODEX_HOME/skills/` 链接。未设 `CODEX_HOME` 时使用 `~/.codex/skills/`。已有链接指向同一份源码时会复用。遇到同名目录、断链或其他目标时，整批停在预览阶段。

旧安装迁移前，先核对差异并把原目录备份到两个发现目录之外。需要回退时，核对链接目标，只移除指向本仓库的链接，再将备份放回原位。不要删除链接指向的源码目录。

修改仓内文件后无需重新复制。若当前对话仍显示旧内容，可以新开对话检查 Skill 列表。更多加载规则见 [Codex Skills 文档](https://developers.openai.com/codex/skills/)。

## 检查上游

在 Codex 里可以直接说「用 `$skill-updates` 看看 drawio-skill 最近改了什么，哪些值得合进来」。

也可以运行 `python3 skills/skill-updates/scripts/check.py` 一次检查所有来源。命令末尾可加一个或多个名称。脚本只读取 GitHub 的提交信息，不会覆盖本机文件。

遇到「可能变动」时，先看差异，再决定要不要合入。上游仓库只改了 Skill 目录以外的文件时，脚本不会把这类提交算成该 Skill 的更新。根目录就是整个 Skill 的仓库按全仓比较。

## 收录与修改

- 自编 Skill 放在 `skills/<name>/`，用 `SKILL.md` 描述触发条件和用法。
- 引入第三方内容时记录原始仓库、目录、确切提交和许可。保留源码所需的脚本、模板、署名与许可文件。授权范围不清楚时只留来源链接。
- 本地改动与上游原版分开提交，方便以后比较或回退。仓库没有统一授予所有内容同一种许可。
- 账号配置、凭据、内部资料和运行产物留在仓外。安装一个新 Skill 前，先检查它会读取什么、执行什么、向哪里发送数据。
