---
name: codex-subagent-version
description: 排查或修改 Codex 子代理协议版本（V1/V2）。用于确认当前模型目录或某个已有线程实际用 V1 还是 V2、把模型目录统一为 V1、把旧的 V2 对话原地改成 V1，或排查 Magpie 升级/重连后版本被改回去。
---

# Codex 子代理版本（V1/V2）

Codex 的 multi-agent 工具有 V1 和 V2 两套：V1 根线程用 `multi_agent_v1.spawn_agent` 这类工具，可以跨供应商派发子代理；V2 根线程用另一套（`collaboration.*`），部分供应商下派发会失败（`400 sealed subagent task`），也就调用不了 subagent。先分清要改的是「新建根线程用的模型目录」还是「某个已有线程的记录」——两者互不影响。

## 版本从哪里来

- 新建根线程：由所用模型在 `model_catalog_json` 指向的目录里的 `multi_agent_version` 决定。`[features] multi_agent_v2 = true` 会覆盖目录、强制 V2；没开也不等于强制 V1。
- 已有线程：根线程创建时定下来，之后每轮写进 rollout 的 `turn_context.payload.multi_agent_version`，续聊不会跟着当前目录变；子线程继承根线程。源码 `resolve_multi_agent_version` 的优先级：历史里的版本（`session_meta.multi_agent_version` → 最后一条 `turn_context` → `compacted.payload.resume_metadata.multi_agent_version`）→ 继承 → 老线程默认 V1。

## 诊断

1. 当前生效的目录：`codex debug models`（JSON，遍历 `models`，看 `slug` / `visibility` / `multi_agent_version`）。`--bundled` 才是内置基线。
2. `~/.codex/config.toml`：顶层 `model_catalog_json` 指向哪个文件；`[features]` 有没有 `multi_agent_v2 = true`。
3. Magpie（本机 provider 是 magpie 时）：
   - `~/.config/magpie/settings.json` 的 `codexAgentsV1`（选择性给部分条目写 V1，不是全量保证）、`codexSubagentModel`（固定子代理模型，另一回事）。
   - `~/.config/magpie/applied.json` 的 `codex.at`、`~/Library/Logs/magpie/app.log`、`~/.local/bin/magpie version`：Magpie 升级或重新 apply 会重写 `config.toml`，把 `model_catalog_json` 指回它生成的目录（0.1.6651 起是 `~/.codex/magpie-desktop-models.json`，更早是 `~/.codex/magpie-models.json`），目录里第三方条目常常又是 v2。
   - 新版 Magpie 改走 `openai_base_url`（`model_provider = "magpie"` 行没了）只是接线变化，与 V1/V2 无关。
4. 某个线程的实际版本：`sqlite3 ~/.codex/state_5.sqlite "select rollout_path from threads where id='<thread-id>'"` 查 rollout 路径（`~/.codex/sessions/YYYY/MM/DD/rollout-*-<thread-id>.jsonl`）。看最后一条 `turn_context.payload.multi_agent_version`，并核对 `compacted` 的 `payload.resume_metadata.multi_agent_version`。子线程是 v2 可能只是继承了旧的 v2 根线程，不代表目录是 v2。

## 把模型目录统一为 V1

`scripts/make_v1_catalog.py` 读 `config.toml` 当前的 `model_catalog_json`，把该目录复制成同目录的 `*-v1.json` 静态副本（所有 `models[].multi_agent_version` 设为 `v1`，其余字段不动），备份 `config.toml` 后把 `model_catalog_json` 指过去。`--restore` 切回原目录，`--dry-run` 只打印。

1. 运行 `python3 scripts/make_v1_catalog.py`（`CODEX_HOME` 或 `--codex-home` 指定 Codex 目录）。
2. `codex debug models` 确认每条都是 v1；确认 `config.toml` 只改了 `model_catalog_json` 那一行。
3. 只影响新建根线程。不要直接改 Magpie 的受管目录（会被重写）；Magpie 下次 apply、升级或切模型都可能把指针写回去，要复查；Magpie 新增模型后重跑脚本重建快照。

## 把已有 V2 线程改成 V1（保留对话）

改 rollout 历史即可，不动对话内容。关键是**只做等长字节替换**：分页历史（paginated rollout）在 sqlite 里存了行字节偏移，整行 `json.dumps` 重写或加字段会让偏移失效。`"v2"` → `"v1"` 都是 2 字节，原地改单字节最安全。

1. `python3 scripts/thread_v2_to_v1.py <rollout.jsonl>`：先备份到 `~/.codex/backups/`，再把所有 `turn_context.payload.multi_agent_version` 和 `compacted.payload.resume_metadata.multi_agent_version` 的 `"v2"` 原地改成 `"v1"`，再校验文件大小、行数、每行 JSON 和最终取值。`--dry-run` 只检查不写，`--backup-dir` 可换备份位置。
2. 生效需要重新加载：app-server（`ChatGPT.app` 里的 codex app-server，可用 `ps` 确认）在内存里缓存已加载线程，改磁盘不会立刻生效。**退出并重新打开 Codex / ChatGPT 应用**，再进那个对话，会走冷 resume 读改后的 rollout。
3. 重启前别在该对话发消息：内存里还是 V2 的会话会再写一条 v2 的 `turn_context`，把最新记录覆盖回 v2，得重跑脚本。
4. 桌面端切走对话不一定会 `thread/unsubscribe`（默认还要 idle 60 秒才 unload），所以重启应用最可靠。
5. 回退：把备份文件覆写回去再重启。

验证：在该对话发一句话，看新追加的 `turn_context.payload.multi_agent_version` 是 `v1`；工具名会变成 `multi_agent_v1.*`。

## 常见陷阱

- `codex debug models` 全 v1 ≠ 旧线程已是 v1：`--bundled` 与生效目录不同，旧线程也不看当前目录。
- `features.multi_agent_v2 = false` 不能把目录里的 v2 变成 v1。
- 别把 Magpie 的 `codexAgentsV1 = true` 当成「全 V1」：它只选择性覆盖部分条目。
- 只改目标 thread 的 rollout；别的旧 V2 线程、它的子线程各有自己的文件。
- 改之前先备份。app 开着时改也可以（原地写、不变长度、不动 inode）。
