---
name: verification-gate
description: Use before ANY completion claim, PR, or external post - requires fresh evidence in the current message, self-refutation of each factual claim, and FAIL means no release
license: MIT
attribution: methodology distilled from Correctover field operations; plan/execute/debug framework inspired by obra/superpowers (MIT)
---
# 第三波技能吸收判读（2026-12-23「全量干」令）

**源**：obra/superpowers main（15 技能全清单 API 实证）。已吸收 6（12-09/12-11 两波），本轮补齐候选 7（排除 2 个 meta：using-superpowers/diagnosing-superpowers）。原文全存 `absorbed-20261223/`。

## 逐份判读表（学什么 / 不学什么）

| 技能 | 学什么（入工作流） | 不学什么（边界） | 采纳档 |
|---|---|---|---|
| brainstorming | 分级判据：请求内含全部→直接干；单文件+缺省明显→干+报缺省；非平凡缺口→先对话再动手。「先列路径再选」与我们完全了解→计划→策略铁律同构 | "MUST before ANY creative work" 强制对话步——主人指令极简文化，过度请示=违规（主动干完令优先） | 判据并入 |
| dispatching-parallel-agents | 一域一 agent；subagent 永不继承会话上下文，prompt 自包含构造；多失败独立性判据图 | 无 | 判据并入 |
| finishing-a-development-branch | **未提交文件铁律：`git status --porcelain` 列出的文件不属于你，rm/git clean/stash/restore/worktree remove --force 全禁；问了没回=保留**。测试红=停，修完才谈整合 | 分支整合菜单流程（我们多直推 main 小仓） | **硬规则入宪法** |
| receiving-code-review | 三步：先验证再实现、不懂先问、技术正确>社交舒适——与真实铁律同构 | 无 | 判据并入 |
| requesting-code-review | 大功能完成/merge 前强制派 reviewer subagent（隔离上下文+BASE_SHA/HEAD_SHA 区间+模板化） | 无——落地为 9+9 的补充层：披露/PR 出膛前可派对抗审查 subagent | 工具化待办 |
| subagent-driven-development | 双层 review 结构（每任务 task-review+末次 whole-branch review）；Rulings not stalls（12-09 已吸收）；narration 最小化 | 每任务 fresh subagent 成本过大——仅 ≥5 步大计划启用 | 条件启用 |
| using-git-worktrees | Step 0 先探测已有隔离（git-dir≠common-dir 即在 worktree）+ submodule guard | native worktree 工具层（环境无此工具） | reference |

## harvest 六份状态终判（12-03 采摘→今日结账）

| 文件 | 判定 |
|---|---|
| official-skill-creator | 按需参考手册（新技能出膛时取用；本波即按其结构出判读件） |
| official-mcp-builder | 按需参考（MCP 主场已知，做新 server 时取） |
| official-webapp-testing | 按需参考（走查类任务时取） |
| official-frontend-design | 按需参考（站点改版时取） |
| official-claude-api | 已熟知（知识面内），留档 |
| community-self-improving-agent | **已融合**（12-02 记忆自进化 v2 即其落地） |

## 本波新增硬规则（宪法级，入 SYSTEMATIC 文档）

1. **未提交文件铁律**（源：finishing-a-development-branch）：任何清理动作前先 `git status --porcelain`；列出的未提交文件零删除路径，问了没回=保留+交回主人。
2. **reviewer subagent 闸**：对外披露/PR 出膛前的可选对抗层——派隔离上下文 reviewer 以「最挑剔审查者」视角打 SHA 区间（4b 条 Greptile 教训的工具化路径）。
3. **分级启动判据**（源：brainstorming）：「请求完整→干；缺省明显→干+报；非平凡缺口→一问再干」——补齐主动干完令与请示铁律之间的模糊带。

**吸收验证**：7 文件字节级落盘（17707/6078/11376/6203/2522/19980/8671B），判读当轮完成，无 TODO 残留。
