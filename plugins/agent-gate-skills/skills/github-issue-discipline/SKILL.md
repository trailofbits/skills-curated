---
name: github-issue-discipline
description: Use before posting any GitHub issue, comment, or disclosure - attribution verification, assertion-grade triage, and read-back full-text reconciliation after posting
license: MIT
attribution: methodology distilled from Correctover field operations; plan/execute/debug framework inspired by obra/superpowers (MIT)
---
# GitHub Issue 出膛纪律（2026-12-21 fastmcp 双事故固化；2026-12-22 五查升级）

## 出膛前五查
1. **Issue 模板**：目标仓 `.github/ISSUE_TEMPLATE/` 有模板必逐字段套用（fastmcp 要求 `### Library` + `### What happened?`，缺了 format bot 拦截留痕）——新仓首发前先 GET 仓 contents 看模板目录。
2. **现成线程优先**：search 相关关键词，有开放线程→评论；无线程且确有价值→新 issue（宁准勿泛，硬蹭=刷屏）。
3. **零 CTA 零价格**：技术问题框（"我找不到文档依据，若已实现请指路"）> 结论框。
4. **正文回读对账**：POST 后 GET 回读 body 逐字比对（api 返回 id≠发出）。
5. **callgraph-gate v2 强制（12-22 agentscope #4983 二犯固化）**：凡安全/行为/路由类断言，出膛前必跑 `python3 tools/callgraph-gate.py --repo <repo> --symbol <目标> --entry <入口方法>`，**EARLY_EXITS 全集逐个排除**后才许 POST——「下游代码存在」≠「断言路径可达」（#18667+agentscope #4983 同款二犯：锚点全真/step-0 guard 拦截不可达）。防防御/拦截类框架断言尤其必跑：先 rg 该层全部早退分支再谈下游。「POC 未复现环节」的诚实声明不能替代可达性检查。

## 客户端故障纪律
- **HTTP 错误≠远端未执行**：次级限流/代理层 403 可能是假阴性（12-21 实证：urllib 403，curl 同请求 201 建成）——任何 POST 报错后，第一动作=回查远端对象是否存在（GET 列表/搜索），确认后才可重试或重建。
- **占位/误建对象=立即改正**：PATCH 修正优先于删除（保留时序证据），修正后回读对账。
- 客户端统一用 curl 重试一次再下死结论。

## 格式 bot 应对
- 被拦后：读 bot 评论要求的章节名→PATCH 补段→bot 自动摘标即合规。
- 模板章节是正文的骨架不是装饰——「Library/What happened」缺失会让整个 issue 不可读。
