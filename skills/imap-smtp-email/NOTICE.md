# 来源说明

底层的 `scripts/smtp.js`、`scripts/imap.js` 和依赖清单来自本机 QClaw 安装的 `imap-smtp-email` Skill 包。迁移时的本地元数据为：

- QClaw `_meta.json`：slug `imap-smtp-email`，version `0.0.9`。
- `package.json`：name `imap-smtp-email`，version `1.1.0`，author `QClaw`，license `MIT`。

该安装包没有提供可公开核验的仓库 URL 或提交号，本地副本也未附带独立许可正文，因此本仓不把它登记为可跟踪的 GitHub 上游，也不将原始脚本声称为本仓原创。

Codex 版本由本仓维护：移除对 QClaw 凭证服务的依赖，把配置与密钥迁出 Skill 目录，改用 `IMAP_SMTP_EMAIL_CONFIG` 或 XDG 用户配置路径加载，并更新入口说明。
