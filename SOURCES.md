# Skill 来源与版本

表中链接固定到实际采用的 Git 提交。更新时先比较差异，再移动对应的版本链接。未列出的上游依赖不随这张表自动更新。

| Skill 与来源 | 收录方式 | 版本与许可 |
| --- | --- | --- |
| [drawio-skill](https://github.com/Agents365-ai/drawio-skill/tree/2ee141e0ff183ce76dc405370aeb142c6961aa45/skills/drawio-skill) | 仓内维护 | Agents365-ai，2.1.0，MIT。第三方材料见下文 |
| [zhihu-mediacloud-uploader](https://github.com/zhihu/zhihu-mediacloud-uploader/tree/9c3cd9e8fd2ec959272285ae9e31ae2cea90481c) | 仅记录来源 | 知乎，0.2.0，入口声明 MIT |
| [zhihu-sync](https://github.com/zhihu/ZhihuSync/tree/420a19d305e67960ad1c4eaca651e5aca406f370) | 仅记录来源 | 知乎，0.1.12，入口声明 MIT |

## drawio-skill

以 Agents365-ai 仓库的 `skills/drawio-skill/` 为基线。完整保留了原有的图形索引署名，另外带上三份许可正文，单独复制这个目录时也请保留它们。

本地改动集中在 `SKILL.md`。删除 Codex 校验器不接受的四个顶层字段，版本仍在 `metadata.version` 中。预览图需要实际打开检查，修正后再次查看。无法完成检查时明确标注未验证。

- [主项目 MIT 许可](skills/drawio-skill/LICENSE) 来自同一提交的仓库根目录。
- [图形索引及署名](skills/drawio-skill/data/SHAPE-INDEX-NOTICE.md)、形状检索脚本和 Mermaid 参考资料涉及 [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp)，随附 [Apache-2.0 许可](skills/drawio-skill/data/LICENSE-drawio-mcp)。
- [图标名称清单](skills/drawio-skill/data/lobe-icons.json) 对应 [Lobe Icons v1.91.0](https://github.com/lobehub/lobe-icons/tree/v1.91.0)，随附 [MIT 许可](skills/drawio-skill/data/LICENSE-lobe-icons)。仓内没有打包其图标文件。

## 知乎工具

两个固定版本均在 `SKILL.md` 中声明 MIT，未随附完整的许可文件。这里只保留链接，直接从各自的上游取得源码。两个项目可以分别升级。图片上传、账号授权及运行依赖由原项目管理。
