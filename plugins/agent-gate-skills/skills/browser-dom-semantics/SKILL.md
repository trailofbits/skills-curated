---
name: browser-dom-semantics
description: Use for any browser page operation - DOM semantic layer only (snapshot/click ref/evaluate), pixel coordinates reserved for native dialogs, escalate after 2 unresponsive rounds
license: MIT
attribution: methodology distilled from Correctover field operations; plan/execute/debug framework inspired by obra/superpowers (MIT)
---
# Skill: browser-dom（云端浏览器 DOM 语义操作层）

_2026-12-02 立，吸收 vercel-labs/agent-browser skill + Playwright MCP 最佳实践 + 12-02 数交所实战。适用：AgentBay 云电脑 wuying playwright MCP 工具集。_

## 四能力对位

| 能力 | 工具 |
|---|---|
| 语义（结构理解） | `browser_snapshot` → a11y 树带 `eN` ref |
| 能看 | `browser_take_screenshot`（落云盘）+ `shell base64` + `read_file` 拉回（二进制会被工具层拦，必须 base64 文本过境） |
| 准确填写 | `browser_fill_form` / `browser_type` 按 ref，填写后 `browser_evaluate` 回读值复检 |
| 复检 | `browser_evaluate` 断言（URL/元素存在/disabled 状态/值回读）+ console messages |

## 通道与调用

```python
# 会话: browser_context=BrowserContext(context_id="sjdj-login-persist", auto_upload=True)
sess = AgentBay().get(sid).session
sess.call_mcp_tool('browser_navigate', {'url': ...})     # tool_name 不带 server 前缀
sess.call_mcp_tool('browser_snapshot', {})
sess.call_mcp_tool('browser_click', {'element': 名称, 'ref': 'eN'})
sess.call_mcp_tool('browser_fill_form', {'fields': {...}})
sess.call_mcp_tool('browser_evaluate', {'function': '() => {...}'})
sess.call_mcp_tool('browser_take_screenshot', {'filename': '/tmp/x.png'})
sess.call_mcp_tool('browser_run_code', {'code': ...})     # addCookies 等高级操作
sess.call_mcp_tool('shell', {'command': 'base64 -w0 f > f.b64'})
sess.call_mcp_tool('read_file', {'path': '/tmp/f.b64'})   # 文本回传再 b64decode
```

工具脚本：`tools/sjdj-dom.py <action> [args]`（install/nav/snap/click/fill/eval/shot/dialog/type/key）

## 铁律（12-02 实战+官方 skill 固化）

1. **每次交互前必 snapshot**；导航/弹窗/DOM 变化后 ref 必漂移——旧 ref 一律作废重抓（12-02 踩过：e23 过期点击落空）。
2. **点击后必须复检**：URL 变化或目标元素出现才算成功；无响应 2 次即换策略（disabled？iframe？tab 没切？）。
3. **填表后回读复检**：`evaluate` 取 input.value 比对，禁「调了 API 就算填了」。
4. **等待用轮询断言，不硬 sleep>10s**；页面 JS 渲染坏死时重 navigate 而不是干等。
5. **二维码/图形验证码**：canvas 渲染 a11y 树不可见——`browser_take_screenshot` + 依坐标裁剪（DOM 渲染稳定，坐标可信）；发主人前先 PIL 检测码区非空。
6. **登录态持久**：browser_context auto_upload——登录成功后 state 存 context，会话回收可恢复；首次登录后立刻验证受限页可达。
7. **a11y 树在 iframe 内**：iframe 元素 ref 带 `f2eN` 前缀。
8. **层级红线**：页面内操作只走 DOM 层；computer 坐标点击仅限 GTK 对话框/桌面 UI（SOP 三层控制栈）。
9. **cookie 注入速判**：旧 cookie 注入后导航受限页落回 /login/main 即判过期，3 秒内转密码/扫码路，不重试。
10. **多步流程每步落档**：snapshot 存 /tmp/snapN.json，断言结果写流程日志，会话死后从最后 snapshot 续。

## 反模式（黑名单）

- ❌ 像素坐标点网页（盲人摸象，页面一变全错）
- ❌ 用旧 ref（页面重渲染后）
- ❌ 只截图目测，不 evaluate 断言
- ❌ read_file 直传二进制（被 sensitive-content 拦截，白费一轮）
- ❌ 硬 sleep 大循环（SOP 504 死线）

## 会话保活（12-02 根因修复·必读）

**会话死亡根因=空闲计时器到期被平台回收，非平台病**。SDK 原语：
- `sess.keep_alive()`：调 RefreshSessionIdleTime 刷新计时器——**保活守护 `tools/ab-keepalive.py` 每 5 分钟自动调**（任何云电脑任务开工先确认 `/tmp/keepalive.log` 在跳）
- `sess.beta_pause()/beta_resume()`：长间隔（等主人扫码/报码）先 pause 省资源保状态，回来 resume
- Context（sjdj-login-persist）只同步 context 显式声明的目录，**不覆盖浏览器 profile**——登录态持久靠 cookie dump：登录成功立刻 dump cookies 存沙箱，新会话 `browser_run_code` addCookies 注入
- context sync OSS credential timeout=暂态，重建重试即可

- 平台：https://sjdj.sipa.sh.gov.cn/ （#/login/main → 个人一网通办登录 → zwdtuser 扫码）
- 凭据：.secrets/sjdj-account.txt（老用户登录=手机号+密码+图形码+短信码，短信需主人）
- 受理单：#/sys/selfList（未登录跳 login/main 即会话失效）

## 本地 Playwright 直连 sjdj 平台（2026-12-11 主人令「准备工作做足」后固化，AgentBay 停用后的主通道）

18. **会话寿命短**：扫码登录实测 7～19 分钟即被踢（弹窗「当前用户密钥更新，请重新登录」）。**出码前凡能离线准备的必须全部备齐**（字段值、长文本定稿、附件签字件、数据包、全流程脚本）；扫码后由无人值守脚本 `tools/sjdj-new-apply-run.py` 一口气跑到「提交」前，人只判读留底后点一下。先出码再想下一步=白耗主人一次扫码（12-11 连犯两次）。
19. **浏览器常驻**：`tools/sjdj-live-browser.py`（`setsid nohup … < /dev/null &`，CDP 9333）登录后不关，各步 `connect_over_cdp` 附着同一 page；每次新开 context 重进表单页=已填内容全丢。必须 setsid 启动，否则被上一条 Bash 的超时连带杀掉。
20. **先查弹窗再动手**：页面内任何动作前先检测登录提示弹窗（kicked），出现即停。18:36 实测：下拉点不开是弹窗拦截，不是选择器问题——盲改选择器=浪费登录窗口。
21. **填前先量字段**：列 `input/textarea` 的 disabled/readOnly/maxLength；系统预填并锁定的（证件号、姓名）不填；四个长文本 maxLength=500（「其他」300），出稿先 `len()` 断言。
22. **Element Plus 下拉**：`locator('.el-form-item .el-select').nth(i).click()` 真点击才展开；选项用 `.el-select-dropdown__item:visible` 且**精确匹配 `^文本$`**（「交易」会同时命中「不交易」）。级联用 `.el-cascader-node:visible` 逐级点。
23. **提交纪律**：脚本永不点含「提交/确定/确认」的按钮；到确认框前自动停，整页留底截图+页面文本回读，人判读后再点。
24. **签字件复用纪律**：正文改了，申请表必须用平台新生成的那份重签，旧签字件只可用于内容未变的声明/承诺书。日期整行同字号（年份被空格压小时月/日跟着同号）；「日 期：」开头的模板要按 年→月→日 顺序定位日期位（`date_words`），否则认到行首的「日」。


### 新建登记全流程实测补充（2026-12-11 20:05 跑通，受理号 202612110000024）

25. **步骤条三步**：基础信息 → 文件存证（数据本体 zip/rar ≤200M，系统给 MD5 存证哈希，须与本地 md5sum 比对）→ 附件上传（申请表/权益归属声明/承诺书三个必传槽 + 委托书选传；页底只有「上一步/提交」，点「提交」才出「请确认是否提交申请表?」）。平台响应慢：点「下一步」后等 5～6 秒并核步骤条 active 项，不要 3 秒就判失败。
26. **级联**：按 `.el-cascader input` 序号定位（**选中后 placeholder 属性消失**，按 placeholder 找会 0 命中）；所属区域是**三级，必须点到区**（如 福建省/厦门市/湖里区），行业两级；先读 value 已含全路径就跳过（幂等）；可见节点用一次 evaluate 取数组再按下标点。
27. **下拉**：点开后 `wait_for(visible)` 目标项再点，选完校验；选项必须 `:visible` + `^文本$` 精确匹配（隐藏的已选项会被 .first 命中）。输入框的 value 不出现在 innerText，回读断言对 input 用 input_value。
28. **下载按钮（.down_btn）**：CDP 附着模式下 download.save_as()/response.body() 得到的字节**损坏**（头尾对、中间 zlib 报错）；正确做法=点击时监听响应 URL，在页面内 `fetch(url,{credentials:'include'})`→arrayBuffer→base64 回传解码。
29. **申请表签字栏页数随内容变**（12-11 实测 5 页签在第 5 页）：签名脚本按「申请人签字/盖章」锚找页，不硬编码页码。声明/承诺书用系统模板下载件与既有签字件源做正文逐字比对，一致才沿用。
30. **出码后失败别硬耗登录窗口**：每次续跑只改一个已确诊的点，改完立刻 resume；连续两轮没进展就停下离线研究（HTML 快照 `page.content()` 先存）。**禁用 `pkill -f <脚本名>`**：模式会匹配到当前 Bash 命令行把 shell 自己杀掉，后续落档全丢（12-11 20:06 实证）——结束常驻浏览器用记录的 PID 或 CDP 的 `browser.close()`。

31. **通用重提脚本 `tools/sjdj-new-apply-v2.py`**（48968 实测流程固化，按步骤条自动续跑，幂等）：参数化 `reports/sjdj-修正-20261211/cases/<单>.json`（字段见 cases/README）；内建断言：回读一致、平台存证 MD5=本地、系统版申请表必含/必不含文字、模板含产品名、附件槽文件名、签名件含姓名；到确认框自动停，人工判读留底后 `--submit` 点确定并回读受理单列表。**禁项检查进参数**（form_must_not：全球首个/首创/国内首个/按周等）。

### 12-11 20:4x 两单重提实测补充（v2 脚本已修，供后续各单复用）

32. **常驻浏览器不要按短超时关**：`tools/sjdj-live-browser.py` 原 5.5 分钟 TIMEOUT 即 `b.close()`，主人后到的扫码无人接（白扫一次）。现 20 分钟且超时不关。登录成功的判据=`#/login` 不在地址栏 **且** `#/sys/` 在 **且** 登记表单出现——一网通办有时内嵌在平台域名下，地址栏不变，只看域名会误判成功。
33. **改脚本前先读全被替换的代码段**：给 v2 加「参数预检」时用切片替换，把中间的「等登录成功」循环整段覆盖掉（脚本不等登录就开跑）；另一个循环少了层括号。改完必跑 `py_compile` + `--check`，并在真机首轮盯住第一次进入等待态。
34. **固定定位弹层不可用 offsetParent 判可见**（Element Plus 的 `.el-overlay-message-box` 为 fixed → offsetParent 恒为 null）：用 `getComputedStyle(e).display!='none' && e.getClientRects().length`（`JS_BOX`）；确认框出现可慢到 20 秒；「提交/确定」用页面内 `element.click()`，Playwright 的 locator.click() 会因「被遮挡」一直重试到超时。
35. **输入框回读**：平台 fill 后会异步重排一次，立刻读可能假不一致——等 450ms 再读，不一致重填最多 4 次。
36. **附件步页面不显示产品名**：不能用「页面含产品名」断言是哪一单；用步骤条+槽位文件名+提交后受理单列表回读为准。签字区留底按「申请人签字/盖章」锚的实际 y 裁（内容长短会移动签字栏），不用固定坐标。
37. **大文件慢通道**：Zenodo 直连 ~15KB/s；支持 Range 时按 40 段并发各取一块（20 秒内完成）；**拼接按数字序**，`cat parts/p*.bin` 是字典序（p0,p1,p10…）会拼坏，必须循环下标拼接并用官方 MD5 校验。

38. **受理单草稿删不掉**（12-11 实测）：个人端无删除入口（列表无勾选/详情只读/编辑页仅保存·返回·下一步）。草稿无受理号不进公示。处理=保留不追删；每单 `--submit` 后回读 selfList 时核对「同名且状态=待形审」行存在且受理号连续，防误把旧草稿当已提交件。
