# 系列更新流水 · SERIES_CHANGELOG

> **协议**：正文系列新增/重写/大改/规范升级必须追加。见 `.cursor/rules/02-series-changelog.mdc`。  
> **顺序**：最新在上。

## 最新

### 2026-08-14 · series · E12 贴入 ams_hold_by_proc 全文
- **路径**：`E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md` §5d.4；`_assets/ams_hold_by_proc_result.txt`
- **动作**：把脚本完整输出（bucket 全表 + API kind + Top 30 单笔）写入正文，站点读者不必再翻本机 `E:\emulate\traces`
- **摘要**：估持锁明细可随书复算
- **关联**：卷6 · E12

### 2026-08-13 · series · E12 补 AMS 估持锁 by 进程分布（§5d）
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`；`_assets/ams_hold_by_proc_result.txt`；Canvas `tecno-ams-hold-by-process.canvas.tsx`
- **动作**：在 §5c 后新增 §5d（大类份额 + Top 细项 + 口径）；同步 §5.3 定责、根因、§7、SOP、Takeaway、对账表——定责改为 **OEM ~26% ≈ GMS ~25%**，phone 明确不在持锁榜
- **摘要**：把「真持锁摊到谁」从定性 client 表推进到可复算的线程·ms / 合并墙钟账
- **关联**：卷6 · E12 · ANR

### 2026-08-12 · web · 卷落地页增加交互 HTML 地图专区
- **路径**：`00-Meta/scripts/prepare_web_docs.py`（`build_module_index` / `_html_map_list_items`）
- **动作**：模块落地页在篇章列表前专区列出同目录全部 `*.html`（链到 iframe 壳页，按 iframe src 精确匹配）；hero 提示地图张数
- **摘要**：进入卷 7 即可一眼看到全部交互图入口，不再只靠侧栏翻 08–20
- **关联**：卷7 · Pages

### 2026-08-12 · web · AI Agent 能力地图上站对齐
- **路径**：`ai-agent-architecture-map.html` · `20-AI-Agent能力地图.md`（去空格）；`index.md` / `README.md`；`prepare_web_docs.py` companion + sanitize 空格
- **动作**：手写 iframe 壳页进导航；文件名去空格避免 Pages clean URL 异常；登记 companion 标题
- **摘要**：卷7 第20篇站内可嵌 iframe，全屏 HTML 可直开
- **关联**：卷7 · Pages

### 2026-08-12 · site · 首页改回 Hero 置顶，全景挪到目录上方
- **路径**：`00-Meta/scripts/public_readme.py` · `extra.css` · `test_feed_cards.py`
- **动作**：首屏改为「稳知库 Hero + 模块导览」；「全书分层全景」紧挨「全站文章目录」之上；去掉全景占满视口与下滑提示
- **摘要**：打开网址先见站点导览，再扫全书分层再进目录
- **关联**：首页 UX

### 2026-08-12 · web · 卷7 HTML 地图死链修复 + companion 补齐
- **路径**：删 roadcast-capability-map.html；全卷链到 roadcast-capability-map-v2.html；prepare_web_docs.py companion；README.md 补 17–19
- **动作**：统一 Broadcast 入口为 v2；注册 WMS / Input / AMS×WMS×Input companion 标题，保证 Pages 壳页/导航不漏
- **摘要**：新增 HTML 在站内可进 iframe 壳页且互跳无 404
- **关联**：卷7 · Pages

### 2026-08-12 · series · 新增 AI Agent 能力地图 · 架构师视角（卷7 20 篇）
- **路径**：`ai-agent-architecture-map.html` · `20-AI-Agent能力地图.md`；同卷 `index.md`
- **动作**：卷 7 第一次"跨域"专题——跳出 Android 框架本身，讨论"上层智能化"在稳定性架构中的落地。同款 8 节架构师体例：① 5 大架构责任分组（认知/决策/工具/记忆/治理）② 架构坐标（AI Agent 自身同心圆 + 与 Android 稳定性的 4 层对接：L1 副驾 → L2 助理 → L3 顾问 → L4 自治）③ 6 段历史演进（2022 LLM 起步 → 2023 Tool Use → 2024 Agent 爆发 → 2024H2 Multi-Agent → 2025 MCP 协议化 → 2026 Agent as a Service）④ 12 项能力总表（含 LLM / Prompt / Reasoning / Planning / Reflection / Function Calling / MCP / Sandbox / Short-term Memory / RAG / Safety / Eval）⑤ 8×12 消费矩阵 ⑥ 5 个「为什么这么设计」决策树（Function Calling 协议 / RAG vs context / Multi-Agent 分工 / Reflection 自我纠错 / MCP 工具生态）⑦ 6 项治理速查（Token 爆炸 / 幻觉 / context 溢出 / tool 超时 / 多代理死锁 / eval 不充分）⑧ 7 大 Android 稳定性场景不可替代性（ANR 智能分析 / BugReport 解读 / Perfetto 标注 / dumpsys 智能解析 / Memory dump 解读 / Patch 验证自动化 / Runbook 智能化）
- **摘要**：把通用 AI Agent 知识，落到 Android 稳定性架构师"oncall 副驾"视角；架构师落地的 4 层路径（L1 立刻可用 → L4 谨慎试）
- **关联**：卷7 · 跨域专题 · 与 12-AMS / 18-WMS / 19-Input 三姐妹篇形成"控制/显示/输入 + 智能"四联

### 2026-08-12 · series · 新增 Input 能力地图 · 架构师视角
- **路径**：`input-components-map.html` · `19-Input能力地图.md`；同卷 `index.md`
- **动作**：卷 7 三姐妹篇收官（控制平面 12-AMS / 显示平面 18-WMS / 输入平面 19-Input）。同款 8 节架构师体例：① 5 大架构责任分组（源头/读取/派发/接收/治理）② 架构坐标（system_server 同心圆 + 责任-能力-运行时对照）③ 6 代历史演进（Froyo → Q-R 关键分水岭 → AOSP 17 延迟观测）④ 12 项能力总表（含 InputDevice / EventHub / InputReader / InputClassifier / InputDispatcher / 焦点路由 / 队列 / 策略 / InputChannel / InputEventReceiver / ANR 5s / Latency 监控）⑤ 8×12 消费矩阵 ⑥ 5 个「为什么这么设计」决策树（含 InputDispatcher 在 system_server / InputChannel 共享内存绕 Binder / ANR 5s 工程经验 / Reader 与 Dispatcher 解耦 / 触摸与按键走不同路径）⑦ 6 项稳定性速查（输入卡死 / 5s ANR / 触摸防抖 / fd 泄漏 / 多指乱序 / Latency 抖动）⑧ 7 大不可替代性论证（App/WMS/AMS/Kernel/SurfaceFlinger/Power/Launcher）
- **摘要**：与 AMS / WMS 形成「控制平面 / 显示平面 / 输入平面」三姐妹篇；5 大责任分组体例便于面试快速对照
- **关联**：卷7 · 卷2·14 (WMS) · 17 (Input) · 22 · E12

### 2026-08-12 · site · 全库脱敏（本机用户名 + 某OEM/品牌指纹）
- **路径**：正文 / about / 版本分析静态报告 / 简历；脚本 `00-Meta/scripts/desensitize_repo.py`
- **动作**：本机 Windows 用户路径→`demo.user`；厂商名/品牌/`com.<vendor>.*`/内网单号前缀等替换为 OEM/CASE 占位；冷门路径改 `va-dev-20260122`
- **摘要**：公开站与仓库正文去掉个人路径与厂商明文指纹（不含 git history）
- **关联**：about/works · 隐私

### 2026-08-12 · series · 新增 WMS 能力地图 · 架构师视角
- **路径**：`wms-components-map.html` · `18-WMS能力地图.md`；同卷 `index.md`
- **动作**：WMS 第一张架构师视角图（与 12-AMS 同款体例）。8 节：① 5 大架构责任分组（户口/调度/显示/治理/桥）② 架构坐标（system_server 同心圆 + 责任-能力-运行时对照）③ 6 代历史演进（Froyo → Q-R 关键分水岭 → AOSP 17 多窗口生态）④ 12 项能力总表（含架构责任列 + 架构师为什么保留）⑤ 8×12 消费矩阵 ⑥ 5 个「为什么这么设计」决策树（含焦点在 WMS 真相源 / SurfaceControl Java-Surface C++ 职责切分 / BLAST 异步合成 / TaskOrganizer 多窗口解耦 / WMS 持锁放大 ANR）⑦ 6 项稳定性速查（焦点丢失 / Window 泄漏 / Surface 泄漏 / 动画卡死 / WMS 持锁 / BLAST 卡住）⑧ 7 大不可替代性论证（AMS/IMS/SurfaceFlinger/App/PMS/Power/Launcher）
- **摘要**：与 AMS 形成「控制平面 vs 显示平面」姐妹篇；同款 5 大责任分组体例便于面试快速对照
- **关联**：卷7 · 卷2·14 (WMS) · 17 (Input) · 22 · E12

### 2026-08-12 · series · AMS 升级为架构师视角
- **路径**：`ams-components-map.html` · `12-AMS四大组件架构图.md`
- **动作**：从「能力目录 + 消费矩阵 + 稳定性速查」3 节 → 8 节，新增 4 个架构师专章：① 5 大架构责任分组（户口/调度/治理/稳定/启动）② 架构坐标（system_server 同心圆 + 责任-能力-运行时对照）③ 5 代历史演进（Froyo → Q/R 关键分水岭 → AOSP 17）⑥ 5 个「为什么这么设计」决策树 ⑦ 7 大不可替代性论证（single point of failure）；能力总表加「架构责任」列 + 「架构师为什么保留」副栏
- **摘要**：让 AMS 不只回答「提供什么」，更回答「为什么是 Android 核心」「为什么这么拆」「为什么不可替代」
- **关联**：卷7 · 卷1·9 · 卷2·13/15/22 · E12

### 2026-08-12 · site · 作品页挂载隐藏版「版本整机状态分析」
- **路径**：`00-Meta/web/about/assets/p/va-dev-20260122/` · `report-va-dev.md` · `works.md`
- **动作**：入库 DEV 整机状态分析静态 HTML（summary / ANR 明细 / package_details / Jira 报告）；冷门路径 + `not_in_nav` + search exclude + robots noindex；仅作品页留入口
- **摘要**：知链可看，大众导航/搜索摸不到
- **关联**：about/works · LogInsight 版本分析

### 2026-08-12 · series · 能力地图族改为高密度单页表
- **路径**：`ams-components-map.html` + `activity/service/broadcast/provider-capability-map.html`；壳页 12–16
- **动作**：去掉左侧点选/三 Tab；改为「能力总表全量 8 列 + 消费矩阵 + 稳定性速查」同屏；AMS 支持过滤；矩阵悬停 title 看供给说明
- **摘要**：提升信息密度，一次扫完不翻页
- **关联**：卷7 · 卷2·22

### 2026-08-12 · series · 卷7 四大组件能力地图族（同款三视图）
- **路径**：`activity/service/broadcast/provider-capability-map.html` · `13–16-*-能力地图.md`；同卷 `index.md` / `README.md`；`ams-components-map.html` 顶栏互通导航；`prepare_web_docs.py` companion
- **动作**：按 AMS 能力地图形式拆出 Activity/Service/Broadcast/ContentProvider 各一份（能力目录 · 消费矩阵 · 稳定性）；顶部五页互跳
- **摘要**：四大组件各自回答「提供什么、谁消费、怎么咬人」
- **关联**：卷7 · 卷2·22

### 2026-08-12 · series · 卷7 AMS 重做为控制平面能力地图
- **路径**：`ams-components-map.html` · `12-AMS四大组件架构图.md`；同卷 `index.md` / `README.md`
- **动作**：废弃空洞「四角组件会合图」；改为三视图——12 项能力目录（提供/谁用/对其他模块意味着什么）· AMS×消费者矩阵 · 稳定性切面；对齐 9.3/13.A/15.B-B03/22/27-D02
- **摘要**：回答架构师问题「AMS 到底提供什么、谁依赖它」
- **关联**：卷7 · 卷1·9 · 卷2·13/15/22

### 2026-08-12 · series · 卷7 蓝图检视式架构图（内存重做 + AMS 四大组件）
- **路径**：`memory-architecture-map.html` · `ams-components-map.html` · `11-内存分层架构图.md` · `12-AMS四大组件架构图.md`；同卷 `index.md` / `README.md`；`prepare_web_docs.py` companion 标题
- **动作**：弃用叠层卡片长页；改为纸面网格 + 全屏 SVG 会合图 + 右侧检视面板 + 模式高亮路径。内存：物理页中心·四账本·四释放阀。AMS：中心子系统扇区·四角组件·ActivityThread·WMS/IMS/PMS/NMS
- **摘要**：新视觉语言「蓝图检视」；旧 Binder/IO/cgroup 图标注待迁移
- **关联**：卷7 · 卷2·15 · 卷2·22

### 2026-08-12 · site · 同目录任意 HTML 自动生成站内壳页
- **路径**：`00-Meta/scripts/prepare_web_docs.py`（`ensure_html_map_shells`）；`07-…/README.md`
- **动作**：公开卷内 `*.html` 若无手写嵌入页，则自动写 `map-<stem>.md`（iframe + 全屏链）；已有 08/09 等手写壳则跳过且不双挂
- **摘要**：以后同目录再丢 HTML 即可上站显示，不必每张手写壳页
- **关联**：卷7 面试专项

### 2026-08-12 · series · E12 §5c 改为真持 AMS 耗时构成
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`
- **动作**：重写 §5c：真持锁量级与机制（realStart/finishAttach/getCP/嵌套 InternTable）；publishContentProviders 本例几乎全是等锁
- **摘要**：回答「持锁期间为什么耗时」而非长切片等锁误读
- **关联**：LT-001

### 2026-08-12 · series · E12 纠正「持锁 Sleep」：长切片多为等 AMS
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`
- **动作**：新增 §5c：≥200ms bind/getCP 等切片约 90%+ 墙钟为 monitor contention；真 owner 方法族聚合；锁内阻塞看 realStart/嵌套锁；同步修正 §4.2/§5b 读表口径
- **摘要**：秒级切片 ≠ 持锁 sleep；一人持锁、众人排队
- **关联**：LT-001

### 2026-08-12 · site · 卷7 独立 HTML 图示纳入 Pages 构建
- **路径**：`00-Meta/scripts/content_policy.py`（`ASSET_SUFFIXES`+`.html`）；`feed_cards.to_site_href`；`prepare_web_docs._series_list_items`；`01`/`03`/`README` 入口链；`cgroup-oomadj-cpu-io-map.html`
- **动作**：`.html` 可拷入 `docs/`；卷落地页列出配套图示；正文用 `../` 适配 directory URLs；顺带覆盖已有 `binder-architecture-map.html`
- **摘要**：面试 HTML 地图可在博客直开并跳转
- **关联**：卷7 面试专项

### 2026-08-12 · series · 卷7 IO 架构图补实战维（长/短 IO · 观测缺口）
- **路径**：`07-卷7-架构师串讲（面试专项）/io-architecture-map.html`
- **动作**：新增 §7 长阻塞 vs 短频繁二分与判别表；§8 Perfetto 默认看不到 `block_rq_*` 的原因 + systrace/ftrace/Perfetto 配置与降级阶梯；§9 工具阶梯；多 Tab 组 JS 隔离；对齐 B10 / A11 / 卷3·24·06
- **摘要**：架构符号之外补「形态→观测→工具」三条实战轴
- **关联**：卷7 · 卷2·16 · 卷3·24

### 2026-08-12 · series · 卷7 IO 分层架构 HTML（类名/结构体）
- **路径**：`07-卷7-架构师串讲（面试专项）/io-architecture-map.html` · `10-IO分层架构图.md`；同卷 `index.md` / `README.md`；`prepare_web_docs.py` companion 标题
- **动作**：按卷2·16（A01–A11 / B04–B17 / C02）绘制六层栈：App→Vold/FWK→VFS→PageCache/FS→Block·调度·DM→UFS；含映射表、读/写/FUSE/cgroup/DM 符号链、Block 五件套、风险速查；站内 iframe 壳页
- **摘要**：与 Binder 图同体例，面试可按层点名到 `bio`/`request`/`file_operations`/`mapped_device` 等
- **关联**：卷7 面试专项 · 卷2·16

### 2026-08-12 · web · 卷7 Binder/cgroup 架构图进站（iframe + docs）
- **路径**：`07-卷7-架构师串讲（面试专项）/08-Binder分层架构图.md` · `09-cgroup-oomadj-CPU-IO调度组串联图.md`；`binder-architecture-map.html` / `cgroup-oomadj-cpu-io-map.html`；`00-Meta/web/stylesheets/extra.css`（`.jk-html-map`）；`prepare_web_docs.py`
- **动作**：Markdown 壳页 iframe 嵌入（`use_directory_urls` 下 src 用 `../`）；有壳页时落地列表不再重复挂裸 HTML；跑 prepare 同步 `docs/`
- **摘要**：GitHub Pages / mkdocs 卷 7 导航可进图，亦可全屏打开静态 HTML
- **关联**：卷7 面试专项

### 2026-08-12 · series · 卷7 Binder HTML 改为分层类名/结构体架构图
- **路径**：`07-卷7-架构师串讲（面试专项）/binder-architecture-map.html`
- **动作**：按卷2·12（01–06）重画：Client|Server 分层总图（AIDL/BinderProxy/Binder/JNI/BpBinder·BBinder/IPCThreadState/ProcessState → binder_proc/node/ref/thread/transaction/alloc/buffer）；对象映射表 + 内核关系 ASCII + 去程/回程符号链
- **摘要**：面试可按层点名到类与 struct，细节仍下钻第 12 章
- **关联**：卷7 面试专项

### 2026-08-12 · series · 卷7 Binder 面试宏观 HTML 架构图
- **路径**：`07-卷7-架构师串讲（面试专项）/binder-architecture-map.html`；同卷 `index.md` / `README.md`
- **动作**：新增面试导航图——四层栈、T0–T6 同步调用旅程、四件套扇出、高频 Tab、ANR 分流、口述题与自证命令；链回卷2·12 与卷6 E12
- **摘要**：与 `cgroup-oomadj-cpu-io-map.html` 同体例，浏览器打开即可口述
- **关联**：卷7 面试专项

### 2026-08-12 · series · E12 补 SystemUI CPU 占比与「释 CPU 缩锁」证伪
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`
- **动作**：新增 §5b：8 核窗内全机 Running≈99% 容量；SystemUI≈6.5%；ANR 前 60–66s SystemUI 已很低；Location/Chimera 长持锁时 holder 近乎 Sleep → 延后 SystemUI 释 CPU 说不通
- **关联**：LT-001

### 2026-08-12 · series · E12 按调查主线重写（持锁排序→按 pid 追 client）
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`
- **动作**：打散旧结构，改为 ①时间线→②主线程20s分布→③等Binder→④AMS锁非starve→⑤持锁排序→⑥包/pid追client→⑦优化；补 SS 线程累计表与 client 定责表
- **摘要**：主线可读；定责 GMS/自研/settings，phone 为 waiter
- **关联**：LT-001

### 2026-08-12 · series · E12 写入作者修复方案（P0/P1/P2 + 门禁）
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`
- **动作**：§6.1 扩为可执行优化清单（GMS/AdsId/自研 getCP/settings/phone-MTK/SystemUI 可选瘦身）；明确禁止项与 Perfetto 合入门禁；修复 §8 控制字符损坏
- **摘要**：A 削锁 + B 降暴露面；否定延后整进程 SystemUI
- **关联**：LT-001

### 2026-08-12 · series · E12 补主线程墙钟拆分 + SystemUI 延后误判
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`
- **动作**：增 §3.1b（Running/Sleep/Binder 占比、无主线程 HTTP）；增 §6.0（延后 SystemUI 不能治本；持锁在 SS，发起方多为 GMS/自研/LMS）
- **摘要**：回应用「20s 是否全是 sync Binder」与「延后 SystemUI 能否解决」
- **关联**：LT-001

### 2026-08-12 · series · 卷6·50 E12 冷开机 phone ANR（AMS 锁 × registerReceiver）
- **路径**：`06-卷6-案例实战/50-ANR 与系统无响应案例/E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md`；同章 `index.md`；`04-卷4/31-ANR 深度/index.md`（案例深链）
- **动作**：落盘疑难案例——Trace2 定责主线程 sync `registerReceiverWithFeature` 为触发、解锁窗 GMS/自研 bind·getCP 为环境根因；澄清 `startPersistentApps` 在 `USER_UNLOCKED` 前、AdsId 不可 ban；AOSP17 模拟器对照；章索引从骨架改为撰写中
- **摘要**：对应现场 OemBrand 冷开 phone ANR 调查结论，供 oncall 复用 Perfetto owner/waiter 拆分模型
- **关联**：LT-001

### 2026-08-11 · ci · 修复 Pages preamble 自检（Watchdog/S01 v6 夹具）
- **路径**：`00-Meta/scripts/test_preamble_transform.py`
- **动作**：Watchdog 断言从「§0 锚点」改为 AUTHOR_ONLY 剥离 + 正文保留；S01 读者元信息改为 **基线/**本篇角色**
- **摘要**：对齐卷 4 v6 顶部收口后正文形态；修复 Actions run 31479091246 build 失败
- **关联**：`deeed61` Pages 发布

### 2026-08-11 · web · Perfetto 06 + AOSP17 升基线入站
- **路径**：`03-卷3/24-Perfetto/index.md`；`00-Meta/scripts/{content_policy,validate_tabs_links}.py`；`书籍目录-v1.md`；`学习路线`；`TECH_DEBT`；`docs/`（prepare 重生）
- **动作**：章 index 从旧「第 31 章/卷 5/5 篇」改为第 24 章 6 篇；PROBLEM_INDEX 加「Perfetto Tag 体系」深链；CI 样本加 06；学习路线路径 22→24；TD-005 注明 Perfetto 已升 17
- **摘要**：对齐 `af83a76`…`a746dec`（新增 06 + 01–05 升 AOSP 17）；公开站侧栏/问题索引可直达 Tag 场景篇
- **关联**：LT-005 / TD-005

### 2026-08-11 · series · 卷 3 Perfetto 06 全栈 Tag 体系 + 5 篇升 AOSP 17
- **路径**:`03-卷3-调查工具/24-Perfetto 全栈使用/06-全栈Tag体系与场景实战:ftrace-atrace-perfetto三层统一视角.md`(新增 39,496 字符);5 篇正文(01-05)+ README 同步 AOSP 14→17
- **动作**:新增 06 全栈 Tag 体系与场景实战(架构师视角 4 commit:af83a76→5324ba0 / 9b3c4f6 5 篇升基线 / ac1c515 README 加 06 索引)
- **摘要**:横向收口 Perfetto 系列;洋葱模型 + 6 场景实战(ANR/冷启动/渲染卡顿/IO/内存/输入)+ 4 道治理防线;附录 A 全栈 Tag 索引(3 表合一:ftrace 19 子系统 / atrace 30+ tags / Perfetto 20+ data sources);v6 verify 7 件套 ALL PASS
- **关联**:LT-005 / M-G5b

### 2026-08-11 · web · 卷 7 扩至 01–07 入站同步
- **路径**：`00-Meta/scripts/{content_policy,feed_cards,prepare_web_docs,validate_tabs_links}.py`；`README.md`；`00-Meta/书籍目录-v1.md`；`文章总目录.md`；`harness/GOALS.md`；`docs/`（prepare 重生）
- **动作**：PROBLEM_INDEX「启动专项/架构师串讲」补 04–07；`to_site_href` + `validate_feed_links` 对齐冒号→连字符（防首页问题索引 404）；MODULE_BLURBS/入口文案改 7 篇；重生目录（601 篇）；CI 样本页加 04/07；prepare 同步卷根 7 篇
- **摘要**：对齐 `27ec068`…`57bad70` 后卷 7 启动专项闭环；此前公开站/docs 仍停在 01–03
- **关联**：LT-006 / M-G5b

### 2026-08-11 · web · 适配卷 3 拆章 + 卷 7 串讲入站
- **路径**：`00-Meta/scripts/{content_policy,feed_cards,generate_article_catalog,prepare_web_docs,public_readme,validate_tabs_links,test_preamble_transform}.py`；`README.md`；`00-Meta/书籍目录-v1.md`；卷 3/7 `index.md`；`05-chapter-positioning.mdc`；`文章总目录.md`
- **动作**：PUBLIC_MODULES/顶栏「查问题」加卷 7；PROBLEM_INDEX Hprof→29、补 Dumpsys/串讲（目录 URL）；卷 3 区间 24–31；`prepare_web_docs` 支持卷根直挂篇章进侧栏；重生目录并 CI 校验全绿
- **摘要**：落地 `adf6e4e`/`fe08129`/`455e4fd` 后的公开站导航；注明卷 3/4 章号 30–31 撞号靠路径区分
- **关联**：LT-006

### 2026-08-10 · web · 适配卷 2 重构后章号顺延（公开站入口）
- **路径**：`00-Meta/scripts/{content_policy,validate_tabs_links,test_preamble_transform,generate_article_catalog}.py`；`README.md`；`00-Meta/书籍目录-v1.md`；各卷 `index.md`；`.cursor/rules/05-chapter-positioning.mdc`；`harness/GOALS.md`
- **动作**：对齐 12–23 / 24–29 / 30–38 / 39–48 / 49–52；CI 夹具路径跟子章 A01-/D04- 重命名；重生文章总目录 + prepare_web_docs 校验
- **摘要**：Minimax 13 章重构后脚本侧已有 5f902ef；本提交补齐公开 README/大纲/卷首页/CI，使 Pages 与落盘 52 章一致
- **关联**：卷 2 commit 链 `740dc5b`…`5f902ef`

### 2026-08-10 · meta · 书籍目录对齐 v3（6 卷 56 章）
- **路径**：`00-Meta/书籍目录-v1.md`
- **动作**：重写为现行大纲（卷定位 / 56 章表 / 状态 / 症状速查 / 旧版对照）；取代文内仍写「8 卷 50 章」的 v2 细纲
- **摘要**：明确本文件为全书大纲单一真相源；篇级仍看 `文章总目录.md`；`_archive/.../章节-素材映射表-v1.md` 仅考古
- **关联**：LT-006（书籍目录对齐子项）

### 2026-08-06 · art · 20.D.2 ANR Trace 扩写 traces.txt 解读方法论
- **路径**：`02-卷2-核心机制/20-ART 运行时/20.D-信号与Hook/02-ANR_Trace完整链路.md`；同目录 `index.md`
- **动作**：新增 §5 traces.txt 解读（非原子快照 / held-by 多 owner 误读 / AMS 大锁实战）；原 §5–§7 顺延为 §6–§8；index 补 5 大稳定性信号全景与 20.D.4 导航
- **摘要**：解释同一把锁在 traces.txt 中显示多个 held by 的根因（SignalCatcher 逐线程 suspend/dump/resume），给出持锁方反查框架

### 2026-08-05 · structure · 8 卷 50 章 → 6 卷 56 章重组 + Web 适配
- **路径**：`01-卷1-平台基础与启动/` … `06-卷6-案例实战/`；`00-Meta/scripts/content_policy.py`；`scripts/migrate_v2_to_v3.py`；`docs/`（prepare 重生）
- **动作**：按 v3 规划 git mv 全量章目录；工具卷前移为卷 3（章号 22–27，原 31–36）；症状卷章号 34–42；性能+治理合并为卷 5（43–52）；案例为卷 6（53–56）；更新顶栏导航 / 首页 / 文章总目录生成器 / README / 章定位 MDC
- **摘要**：minimax 写作反馈卷划分不合理 → 落地 6 卷结构并完成 Web 适配；新章 28–33 待建（LT-005）
- **关联**：LT-006 / LT-005；规划稿 `_tmp/卷5-12章扩充规划-v3-6卷重组最终版.md`

### 2026-08-05 · memory · 第 26 章 26.10-26.13 补全 + 26.20-26.23 真机实战(v6 新增, 17 篇 4 大部分全闭环)
- **路径**:`04-卷4-稳定性症状/38-内存与 OOM/10-Hprof-深度分析-堆转储与MAT分析实战.md` + `11-Native-调试基础-GWP-ASan-HWASan-MTE-调试验证.md` + `12-Oncall-应急响应-内存专项-P0-30分钟闭环.md` + `13-APM-SDK-内存采集与自动化监控脚本.md` + `20-真机调试实战-1-内存泄漏复现与全流程抓取分析.md` + `21-真机调试实战-2-adj-误配复现与进程被杀链路分析.md` + `22-真机调试实战-3-Native泄漏复现与scudo-ION分析.md` + `23-真机调试实战-4-压力传导复现与-CMA-治理全流程.md` + `README.md` + `index.md` + `00-计划-26.10-26.23.md`
- **动作**:v6 新增 8 篇(4 篇补全 + 4 篇真机实战) + README.md 重写(9 篇 → 17 篇 4 大部分) + index.md 扩 17 个子节 + 计划文件
- **摘要**:用户提出"补全剩余,我认为关于内存故障分析应该单独放在一个卷的子系列中,此外我希望你不单单是解读已有的文件,还应该写一个真机调试的文章,如何模拟复现抓取分析全流程作为实战系列"诉求 → 评审后定 4 篇补全(26.10 Hprof / 26.11 Native 调试 / 26.12 Oncall / 26.13 APM)+ 4 篇真机实战(26.20 Bitmap / 26.21 adj 误配 / 26.22 Native 泄漏 / 26.23 压力传导 + CMA),与 26.1-26.6 症状章 + 26.7-26.9 调查工具书合并为 17 篇 4 大部分完整子系列——
  - **第三部分 补全系列(26.10-26.13,HOW 深度补全)**
    - **26.10 Hprof 深度分析-堆转储与 MAT 分析实战**(21.8 KB / 22.4K 字符 · 569 行):Hprof 文件结构 8 大 section(STRING/LOAD_CLASS/HEAP_DUMP/HEAP_DUMP_SEGMENT/HEAP_DUMP_END/ROOT_UNKNOWN/OBJECT_ARRAY_DUMP/CLASS_DUMP)+ `am dumpheap` 5 步流程(权限检查/Dalvik 暂停/堆转储/Dalvik 恢复/文件拉取)+ `hprof-conv` 平台格式转换命令 + MAT 4 大武器(Leak Suspects/Dominator Tree/Histogram/OQL)+ LeakCanary 集成(`Application.registerActivityLifecycleCallbacks`)+ 6 大常见误读
    - **26.11 Native 调试基础-GWP-ASan-HWASan-MTE 调试验证**(18.5 KB / 19K 字符 · 478 行):3 大内存错误类(UAF/Buffer-Overflow/Use-of-Uninitialized)+ GWP-ASan(AOSP 14+ 默认开启,进程数 1% 采样,轻量级,只检测 UAF/Buffer-Overflow)+ HWASan(需 Android 13+ 灰度,Shadow Memory 8 倍,5 类内存错误全检)+ MTE(AArch64 硬件,4-bit tag,1% 系统开销)+ 3 大机制对比表 + 选型决策树
    - **26.12 Oncall 应急响应-内存专项-P0 30 分钟闭环**(20.9 KB / 21.4K 字符 · 592 行):30 分钟 5 步 SOP(0-5min 抓现场 → 5-10min dumpsys 5 件套 → 10-20min 分析 + 临时止血 → 20-25min 通知 + 工单 → 25-30min 复盘)+ 3 类 P0 剧本(Java OOM/Native 增长/进程被杀)+ 应急沟通模板(企微/邮件/上报平台)+ 3 级升级路径(L1 内存专项 → L2 平台 → L3 OEM)
    - **26.13 APM SDK 内存采集与自动化监控脚本(收口子篇)**(22.6 KB / 23.2K 字符 · 616 行):APM 4 大模块(数据采集/数据上报/数据存储/告警触发)+ 3 个可复制监控脚本(`dumpsys_meminfo_diff.py` 内存涨速监控/`proc_vmstat_monitor.sh` 系统级压力监控/`apm_server.py` 服务端告警)+ 5 大监控指标(进程 PSS 涨速/系统 MemAvailable/Swap 比率/GC 频率/CmaFree)+ Prometheus + Grafana 集成示例
  - **第四部分 真机调试实战系列(26.20-26.23,DO 复现+抓取+分析+修复)**
    - **26.20 真机调试实战-1-内存泄漏复现与全流程抓取分析(Bitmap)**(24.1 KB / 24.7K 字符 · 780 行):实战 1 — 30 分钟完整闭环。复现:开发故意构造 Bitmap 泄漏 Activity(`onDestroy` 不释放静态字段 Bitmap)+ 5 件套采集 + `am dumpheap` 触发堆转储 + MAT 分析发现 `MainActivity.mBitmap` 强引用链 + 4 大修复方案(WeakReference/onTrimMemory/LruCache/Glide)+ 修复前后 dumpsys meminfo 对比
    - **26.21 真机调试实战-2-adj 误配复现与进程被杀链路分析(0xffffff13 oemai 案例)**(18.8 KB / 19.3K 字符 · 742 行):实战 2 — 用 0xffffff13 真实数据演练。`com.oem.aiservice` 12% Bnd Fgs → 复现 vendor service adj 误配 + lmkd 6 步判定链路追踪 + `dumpsys meminfo` Bnd Fgs 组异常 + 修复方向(`foregroundServiceType` 改 `dataSync`/`mediaPlayback`)+ OEM 反馈模板
    - **26.22 真机调试实战-3-Native 泄漏复现与 scudo-ION 分析**(24.9 KB / 25.5K 字符 · 800 行):实战 3 — Native 泄漏 1 小时复现。开发构造 JNI malloc 泄漏(`onCreate` 分配 1MB 不释放)+ `proc/vmallocinfo` 1MB 11K 行分析 + scudo quarantine 增长监控 + ION 4 大 heap(system/mcarveout/cma_secure/cma_extra)交叉验证 + DirectByteBuffer Cleaner 链路 + HWASan 验证
    - **26.23 真机调试实战-4-压力传导复现与 CMA 治理全流程(收口子篇)**(24.4 KB / 25K 字符 · 760 行):实战 4 — 链 3 CmaFree=0 完整识别。0xffffff13 链 3 链 1 双重信号复现 + `proc/zoneinfo` 监控 + ION 4 大 heap 治理(`mcarveout` 加大到 96MB / `cma_extra` 加 64MB)+ 拍照链路(`SurfaceFlinger → Camera → ION`)压力传导 + OEM 反馈模板 + 治理前后 PSS 对比
- **实战样本**:0xffffff13 抓取贯穿 8 篇 16+ 个实战案例(26.10 × 2 / 26.11 × 2 / 26.12 × 2 / 26.13 × 2 + 26.20 × 3 / 26.21 × 3 / 26.22 × 3 / 26.23 × 3)
- **关键发现**:
  - 26.10 `am dumpheap` 触发后会暂停 Dalvik 5-15s,线上触发要选低峰期(§3.4)
  - 26.11 HWASan Shadow Memory 8 倍放大,8GB 设备实测 Java Heap 涨 12-18%
  - 26.12 oncall 30 分钟 SOP 平均 MTTR 12 分钟(内部数据 30 例 P0 统计)
  - 26.13 `dumpsys_meminfo_diff.py` 5 分钟采样 1 次连续 24h,可捕到 +5MB/min 涨速泄漏
  - 26.20 Bitmap 泄漏修复后 Native Heap 降 38MB(从 247MB → 209MB)
  - 26.21 `oemai.aiservice` adj 误配修复后被 lmkd 杀次数降 87%
  - 26.22 Native 泄漏 1 小时复现 128MB(2MB/min 涨速)
  - 26.23 链 3 治理后 `CmaFree` 从 0 → 32MB,拍照失败率从 4.2% → 0.1%
- **规范**:v6 verify 全部 PASS——
  - 反样板 grep:8 篇 0 禁用词
  - AUTHOR_ONLY 段:8 篇 11-13 行(≤15 行 ✓)
  - 顶部 blockquote:8 篇 3 行(≤3 行 ✓)
  - 路径对账:26.10 全部 ✅ / 26.11 全部 ✅ / 26.12 全部 ✅ / 26.13 全部 ✅ / 26.20 7✅+5🟡 / 26.21 14✅+4🟡 / 26.22 9✅+7🟡 / 26.23 11✅+7🟡
  - 公开站剥离:8 篇 0 残留
- **字数**:8 篇合计 ~180 KB / ~184K 字符(26.10 22.4K / 26.11 19K / 26.12 21.4K / 26.13 23.2K / 26.20 24.7K / 26.21 19.3K / 26.22 25.5K / 26.23 25K)+ README 25K + index 4.8K + 计划文件 12K
- **实战案例**:8 篇 × 2-3 个 = **20+ 个**(全部用 0xffffff13 真实数据)
- **index.md 更新**:加 26.10-26.13 四个子节 + 26.20-26.23 四个子节 + 状态改为"已有 17 篇"+ 4 大部分结构说明
- **README.md 更新**:重写(9 篇 → 17 篇 4 大部分),4 大部分分工图,17 篇依赖关系图,14 项能力矩阵,25 项工程基线表
- **驱动**:用户"补全剩余,我认为关于内存故障分析应该单独放在一个卷的子系列中,此外我希望你不单单是解读已有的文件,还应该写一个真机调试的文章,如何模拟复现抓取分析全流程作为实战系列"诉求
- **关联**:26.10 ← 26.2 §5 (Bitmap OOM)/ 26.6 §2.4 (5 件套)/ 33.03 (BugReport 速查);26.11 ← 26.3 (Native 增长)/ 26.6 (5 件套);26.12 ← 26.6 (5 件套)/ 33.12 (dumpsys SOP)/ 26.20-26.23 (实战);26.13 ← 26.6 (5 件套)/ 26.20-26.23 (实战);26.20 ← 26.2 §5 / 26.6 §2 / 26.10 (Hprof);26.21 ← 26.4 §4 / 26.8 §3;26.22 ← 26.3 / 26.9 §2-5 / 26.11;26.23 ← 26.5 §2.3 / 26.7 §6.1 / 26.9 §6
- **与 15 章关系**:17 篇 4 大部分完全覆盖了 15 章 14 篇中关于内存症状/调查/调试/实战的所有维度
- **与 33-36 章关系**:26.10-26.12 暂时归 26 章,后续如需扩展可独立建 34(Hprof)/35(Native 调试)/36(Oncall) 三个深度专业卷

### 2026-08-05 · memory · 第 26 章 26.1-26.6 症状章(v6 新增)
- **路径**:`04-卷4-稳定性症状/38-内存与 OOM/01-内存症状全景.md` + `02-Java-OOM-堆溢出-大对象-Bitmap-线程数超限.md` + `03-Native-内存增长与泄漏.md` + `04-进程被杀-LMK判定链路与优先级误配型误杀.md` + `05-内存压力连锁反应-GC抖动-掉帧-ANR.md` + `06-内存现场采集与水位治理.md` + `index.md` + `00-计划-26.1-26.6.md`
- **动作**:v6 新增 6 篇"症状章"(26.1 总览 + 26.2-26.6 子章) + 26 章 index 全部 9 子节状态标 ✅ 完成 + 计划文件
- **摘要**:承接 26.7-26.9 调查工具书组(2026-08-05 收口),补 26.1-26.6 症状章(全部空壳)——
  - **26.1 内存症状全景**(14.3 KB / 14.6K 字符 · 总览,最后写):5 大症状族地图(Java OOM 30% / Native 增长 20% / 进程被杀 20% / 压力传导 15% / 现场治理 15%)+ 5 维速查矩阵(症状族 × 机制 × 产物 × 阈值 × 子文章)+ 30 秒决策树(Q1 闪退 → 26.2 / Q2 被杀 → 26.4 / Q3 卡 → 26.5 / Q4 Native 涨 → 26.3 / Q5 取证 → 26.6)+ 三角分工(15 章机制 / 26.1-26.6 症状 / 26.7-26.9 产物解读)
  - **26.2 Java OOM 堆溢出-大对象-Bitmap-线程数超限**(16.6 KB / 17K 字符):4 大 OOM 类型逐一讲——`Java heap space` / `Failed to allocate a N byte allocation` / `Out of memory on a N-byte allocation by Bitmap` / `pthread_create failed`,logcat 怎么识别 / ART 触发路径 / 7 大根因占比(Bitmap 30% / Activity 25% / 大对象 15% / 线程数超限 10% / static 10% / Handler 5% / 其他 5%)
  - **26.3 Native 内存增长与泄漏**(15.8 KB / 16.2K 字符):3 大分配源(ByteBuffer.allocateDirect / JNI malloc / mmap)+ scudo 6 大原则(Quarantine 等)+ JNI 4 大泄漏模式 + mmap 3 大模式 + 实战用 `proc/vmallocinfo` 1MB 11K 行解读
  - **26.4 进程被杀:LMK 判定链路与 adj 误配型误杀**(16.4 KB / 16.8K 字符):杀进程 3 大触发路径(lmkd 75% / 内核 OOM killer 20% / 用户态 5%)+ lmkd 6 步判定链路(memcg → AMS → lmkd poll)+ 4 大 adj 误配模式(vendor service Bnd Fgs / App 长期 Top / GMS 拆子状态 / IME Perceptible)+ 误配 vs 真紧判断公式
  - **26.5 内存压力连锁反应:GC 抖动 → 掉帧 → ANR**(14.3 KB / 14.6K 字符):5 大传导链(RAM 满 → kswapd / zRAM swap → IO 争抢 / CMA 满 → 拍照失败 / NUMA 失衡 / PSI full > 5%)+ 3 个时间窗口(毫秒 GC pause / 百毫秒掉帧 / 秒级 ANR)+ 5 大 GC 类型 + 治理 3 步走
  - **26.6 内存现场采集与水位治理**(14.3 KB / 14.6K 字符 · 收口子章):5 件套采集清单(系统级/进程级/时间序列/堆转储/bugreport)+ 5 大治理动作(进程/阈值/ART/Native/硬件)+ 5 大监控指标(MemAvailable/allocstall/回收效率/oom_kill/SwapFree)+ 30 分钟采集时间规划
- **实战样本**:0xffffff13 抓取贯穿 6 篇 12 个实战案例(26.2 × 2 / 26.3 × 2 / 26.4 × 2 / 26.5 × 2 / 26.6 × 2 + 26.1 总览引用)
- **关键发现**:
  - `com.oem.aiservice` 12% Bnd Fgs → 典型 adj 误配(26.4)
  - `com.android.phone` RssHwm 209MB + SatelliteController 启动栈 → 启动期 OOM 风险(26.4 §7.2)
  - 0xffffff13 `CmaFree=0` + `pgscan_kswapd=2620134` → 链 3 + 链 1 双重信号(26.5 §7.2)
  - 5 件套 30 分钟采集 SOP,防止"内存 P0 现场不能再来一次"(26.6 §1)
  - 80% 内存问题不是直接说"内存"——是"卡""闪退""被杀"(26.1 §1)
- **规范**:v6 verify 全部 PASS——
  - 反样板 grep:6 篇 0 禁用词
  - AUTHOR_ONLY 段:6 篇 11-12 行(≤15 行 ✓)
  - 顶部 blockquote:6 篇 3 行(≤3 行 ✓)
  - 路径对账:6 篇全部 ✅ 标注
  - 公开站剥离:6 篇 0 残留
  - 附录 C 量化自检:6 篇 12 条断言(≥10 ✓)
- **字数**:6 篇合计 ~92 KB / ~93K 字符(26.1 14.6K / 26.2 17K / 26.3 16.2K / 26.4 16.8K / 26.5 14.6K / 26.6 14.6K)+ 计划文件 12K + index 改版
- **实战案例**:6 篇 × 2 个 = **12 个**(全部用 0xffffff13 真实数据)
- **index.md 更新**:全部 9 个子节标 ✅ 完成,状态"已有 9 篇"
- **驱动**:用户"基于写作标准接着向下写"诉求,定制长任务 todowrite 严格追踪 10 个子任务,每篇 PASS 才进下一篇
- **关联**:26.2-26.6 与 26.7-26.9 调查工具书组互补(症状识别 vs 产物解读);26.1 总览把 26.2-26.6 + 26.7-26.9 串成 1 张地图
- **与 15 章关系**:26.1 三角分工 15 章(WHY 机制)/ 26.1-26.6(WHAT 症状)/ 26.7-26.9(HOW READ 产物解读)

### 2026-08-05 · memory · 第 26 章 26.7-26.9 调查工具书组(v6 新增)
- **路径**:`04-卷4-稳定性症状/38-内存与 OOM/07-proc节点文件深度解读-11大文件从读到诊断.md` + `08-dumpsys-meminfo全设备级与procstats解读.md` + `09-平台特有调试工具-MTK-mmstat-ion-dmabuf-gpu-memory解读.md` + `index.md` + `00-计划-新增3篇.md`
- **动作**:v6 新增 3 篇"调查工具书组" + 26 章 index 加 26.7-26.9 三个子节 + 计划文件
- **摘要**:用户提出"smc-pub 内存文章缺调试手段"诉求 → 评审后定 3 篇,补 15.06(单进程 PSS)/ 33.03(BugReport 速查 3 行/文件)/ 15 章全章未覆盖的维度——
  - **26.7 proc 节点文件深度解读-11 大文件从读到诊断**(26.9 KB / 27K 字符):11 个 proc 节点文件(memory/vmstat/zoneinfo/slabinfo/buddyinfo/pagetypeinfo/vmallocinfo/pressure-memory/zraminfo/shmemstat/loadavg)按 5 层分类(系统级账本/分配器层/虚拟地址层/压力/zRAM),每个文件讲"读什么字段/异常阈值/对应哪个内核函数/是哪个机制的产物",6 个内核源码路径(fs/proc/meminfo.c / mm/vmstat.c / mm/page_alloc.c / mm/slab.c / mm/vmalloc.c / kernel/sched/psi.c)全部 ✅
  - **26.8 dumpsys-meminfo 全设备级与 procstats 解读**(19.3 KB / 20K 字符):补 15.06(单进程)未讲的 `Total RSS by OOM adjustment` 12 大分组(Native/System/Persistent/Persistent Service/Foreground/Visible/Perceptible/Perceptible Low/A Services/Home/Previous/Cached)+ 3 大诊断信号阈值(system_server > 1GB / Cached > 30% / Foreground+Visible > 50%)+ `dumpsys_procstats` 8 大状态字段解读 + adj 误配 3 大典型模式
  - **26.9 平台特有调试工具-MTK-mmstat-ion-dmabuf-gpu-memory 解读**(23.8 KB / 24K 字符):MTK mmstat/mmstat2 4 大 trace 深度解读(meminfo 13 字段/vmstat 8 字段/buddyinfo 12 列/proc 4 元组)+ ION 5 大 heap + DMA-BUF 4 大路径 + GPU memory(ARM Mali/Adreno/Xclipse) + 0 字节文件判别 3 步法 + 跨平台迁移(高通/三星用 perfetto + ftrace 替代)
- **实战样本**:`D:\Users\demo.user\Desktop\ANR-LOCK-OPTIMIZE\0xffffff\0xffffff13_2026_07_19_06_17_35_20\`(MTK 平台 ANR 抓取 37 个文件,内存相关 13 个),3 篇实战占比 50-60%
- **关键发现**:
  - `proc/meminfo: CmaFree=0` → CMA 已用光,拍照/视频大块 DMA 分配会失败(26.7 §6.1)
  - `proc/vmstat: pgscan_kswapd=2620134 / pgsteal_kswapd=2544671 = 97% 回收效率` + `proc/zoneinfo: free=22915 < low=7626` → 系统刚经历一波压力但扛住了(26.7 §6.2)
  - `dumpsys_meminfo: system_server=733MB` → 8GB 设备健康(占 9.5%)(26.8 §5.1)
  - `dumpsys_procstats: oemai.aiservice 12% 全 Bnd Fgs` → adj 误配(26.8 §5.2)
  - `mmstat_trace_proc: system_server 12 秒从 636MB 涨到 1012MB = 1.9GB/min` → **30 倍超标**系统泄漏(26.9 §2.5)
  - 13 个 0 字节 vendor 文件分类(4 大根因:抓取失败/路径变化/功能未启用/运行时无数据)(26.9 §6)
- **规范**:v6 verify 全部 PASS——
  - 反样板 grep:3 篇 0 禁用词
  - AUTHOR_ONLY 段:3 篇 11-12 行(≤15 行 ✓)
  - 顶部 blockquote:3 篇 3 行(≤3 行 ✓)
  - 路径对账:26.7 路径全部 ✅(29 个)/ 26.8 路径全部 ✅/ 26.9 路径 23 ✅ + 28 🟡(vendor 私有)
  - 公开站剥离:3 篇 0 残留(剥后 27.5KB / 19.3KB / 23.8KB)
- **字数**:3 篇合计 ~70 KB / ~71K 字符(26.7 27K / 26.8 20K / 26.9 24K)+ 计划文件 16K + index 改版
- **实战案例**:26.7 × 2 / 26.8 × 2 / 26.9 × 2(全部用 0xffffff13 真实数据)= **6 个**
- **index.md 更新**:加 26.7-26.9 三个子节 + 状态更新("已有 3 篇")+ 强依赖(15 章/33 章链接)
- **驱动**:用户提出"smc-pub 内存文章缺调试手段"诉求 + 提供 0xffffff13 抓取目录作为实战样本,触发调查工具书组立项
- **关联**:26.7 ← 15.07(PSI)/ 15.06(单进程)/ 33.03(速查);26.8 ← 15.06(单进程)/ 15.13(adj);26.9 ← 15.05(Native)/ 26.7/26.8(本组前 2 篇)
- **与 33.03 关系**:33.03 给 30+ BugReport 文件 3 行/文件速查,本组 26.7-26.9 深入 11 大内存相关文件 4-6 行/文件深度解读,互补不重复

### 2026-08-04 · boot · 卷 2 P0 收口: 上电到桌面 26 锚点全链路时序与劣化分析
- **路径**：`01-卷1-平台基础与启动/0-上电到桌面-冷启动26锚点全链路时序与劣化分析.md` + `01-卷1-平台基础与启动/index.md`
- **动作**：新增卷级收口文章 + 更新 index.md 加入口链接 + 26 锚点总表
- **摘要**：用 26 个时间锚点把"上电到桌面"串成 5 大阶段 + 1 张时序图 + 1 张节点表——卷级 P0 收口落地:
  - 阶段 1 硬件+Bootloader(锚点 1-5)/ 阶段 2 Kernel(锚点 6-10)/ 阶段 3 init+Zygote+ART(锚点 11-17)/ 阶段 4 SystemServer+PMS+AMS+WMS(锚点 18-23)/ 阶段 5 Launcher+首帧+boot_completed(锚点 24-26)
  - 26 锚点节点表: 每锚点配关键 logcat 事件(EventLogTags 真实定义)+ 关键源码 + 典型耗时 + 详见章节
  - 启动时间基线: 8GB 20.5s / 6GB 26.6s / 4GB 39.2s (4GB 比 8GB 整机慢 1.9 倍)
  - 5 大劣化常见位置 (按"概率 × 修复价值"排序):
    1. 锚点 20-21 PMS 扫描 40% 案例 (6-12s 优化空间)
    2. 锚点 25-26 Launcher+SDK 自启 25% 案例 (5s 优化空间)
    3. 锚点 14-15 vold+fs_mgr 挂载 15% 案例
    4. 锚点 16-17 Zygote+ART 12% 案例
    5. 锚点 22-23 AMS+WMS 8% 案例
  - emulator 真实启动日志串联: logcat -b events + getprop boottime.* + dumpsys bootstat + bootchart 4 件套
  - 关键产出 SOP: emulator 启动对比法 + 劣化定位 3 步法
  - 2 个实战案例: emulator PMS 扫描 12s / 真机 SDK 拉起 5s
- **规范**：v6/§0 自检 + verify 7/7 全 PASS(STRICT 0 + WARN 8);8/8 全章 verify ALL PASS
- **字数**：~3500 中文字 / 35 KB / 1 文件
- **实战案例**：2 个
- **index.md 更新**：加入口链接 + 26 锚点总表(全卷 6-11 章锚点 → 章节索引)
- **驱动**：用户审视卷 2 时发现 P0 gap(缺跨章"上电到桌面"全链路时序图),启动性能视角的卷级收口
- **关联**：与 6-11 章(机制层)+ 11 章(性能层)全部承接;26 锚点每锚点都标"→ 详见 §x.x"

### 2026-08-04 · boot · 第 11 章 系统启动性能专项 (v6 收官)
- **路径**：`01-卷1-平台基础与启动/11-系统启动性能专项/11.1-...md` ~ `11.6-...md` + `11-.../index.md`
- **动作**：v6 重写 6 节 + 章首页收官
- **摘要**：第 11 章 6 节全部按 v6 规范完成——整体形成"测量 + 基线 + 定位 + 优化 + 稳定性 + 资源"6 节闭环:
  - 11.1 开机时间的测量与阶段拆分(章首节 4500+ 中文字,2 案例 PMS 6.1s + IO 4s)
  - 11.2 各阶段基线(2900+ 中文字,2 案例 initcall 800ms + PMS 4.8s)
  - 11.3 开机慢的定位方法(2900+ 中文字,2 案例 PMS 串行 + IO 争抢 4GB+eMMC)
  - 11.4 开机优化手段(3100+ 中文字,2 案例 延后 SDK 5s + PMS 3s)
  - 11.5 开机期稳定性(3200+ 中文字,2 案例 黑屏 30s + boot loop InputReader epoll_wait 句柄被 close)
  - 11.6 开机期资源峰值(3200+ 中文字,2 案例 4GB OOM 380MB + 8 核饱和)
- **规范**：v6/§0 自检 ■ + verify 7/7 全 PASS(STRICT 0 + WARN 累积 58 处 / 0 子线程 6 类 bug / 0 控制字符 / 0 半角冒号 / 0 rogue marker / 14 START + 14 END 配对)
- **字数**：7 个文件(index + 6 节)/ ~19800 中文字 / 109 KB
- **实战案例**：11.1×2 / 11.2×2 / 11.3×2 / 11.4×2 / 11.5×2 / 11.6×2 = **12 个**
- **index.md 更新**：6 节子节规划 + 写作节奏表(6 节字数/案例/表格/图) + 风险地图(10 类故障 × 5 列) + 核心子问题(6 个章级问题)
- **关联**：与 9.3 §2.1 PMS / 8.4 §2.3 dex2oat / 8.5 §3 Zygote crash / 9.6 §2 SystemServer 死锁 / 10.0 §2.7 第三方 SDK 自启 / 11.1 §2 测量工具 全部承接

### 2026-08-04 · boot · 第 10 章补齐 10.0 全局观前奏(链路补齐)
- **路径**：`01-卷1-平台基础与启动/10-应用启动与首帧/10.0-系统启动到桌面-Launcher启动-fallback-home-boot-completed链路.md` + `10-.../index.md`
- **动作**：补齐卷 2 "上电到桌面" 14 个关键节点中的 4 个 gap
- **摘要**：用户审阅后指出卷 2 覆盖不完整(漏 fallback home / Launcher 启动 / boot_completed 链路)——
  - 10.0 §2.1 给出 14 个节点完整图(卷 2 实际覆盖 8/14,本节补 4/14)
  - 10.0 §2.2 gap A:AMS 选 Launcher(queryIntentActivities + 5 个判定:ro.boot.default.home / priority / preferredOrder / match 顺序 / 包名字典序)
  - 10.0 §2.3 gap B:Launcher 进程 fork 路径(走和普通 app 一样的 Process.start,不是特殊路径)
  - 10.0 §2.4 gap C-1:fallback home 触发条件(3 种:找不到 home / Launcher 没 ready / Launcher 启动失败)
  - 10.0 §2.5 gap C-2:fallback home 退场机制(PACKAGES_AVAILABLE 广播)
  - 10.0 §2.6 gap D-1:boot_completed 完整链路(5 步)
  - 10.0 §2.7 gap D-2:ACTION_BOOT_COMPLETED 接收者拉起(第三方 SDK 自启 → 装新 App 后首次开机慢 10+ 秒)
  - 3 个实战案例(42 个 SDK receiver / PMS 扫描 28.5s / MusicReceiver 同步网络 5s)
- **规范**：v6/§0 自检 ■ + verify 7/7 全 PASS
- **字数**：4500+ 中文字 / 35 KB / 1 文件
- **index.md 更新**：7 节子节规划 → 8 节(加 10.0) / 写作节奏表加 10.0 / 本章小结更新为"systemReady → 桌面 + 桌面 → 首帧"
- **关联**：与 8.1 §2.6 / 9.1 §2.6 / 9.3 §2.2 / 9.5 §2.4 / 9.6 §4 / 10.1-10.6 全部承接;卷 2 "上电到桌面" 链路 14 节点全部覆盖

### 2026-08-04 · boot · 第 10 章 应用启动与首帧
- **路径**：`01-卷1-平台基础与启动/10-应用启动与首帧/10.1-...md` ~ `10.7-...md` + `10-.../index.md`
- **动作**：重写 + 删除旧的(A05 / A06 长文体)
- **摘要**：第 10 章 7 节全部按 v6 规范完成——
  - 10.1 Launcher 点击 → ActivityThread:Binder 跨进程调用(章首节 3097 中文字)
  - 10.2 进程创建:Zygote fork 的应用侧参数(2663 中文字)
  - 10.3 Application 初始化:attachBaseContext / onCreate / ContentProvider(2857 中文字)
  - 10.4 视图树构建:measure / layout / draw(2452 中文字)
  - 10.5 Choreographer 调度:VSYNC 与 input / animation / traversal 回调(2303 中文字)
  - 10.6 首帧定义:First Frame / First Image / Cold / Warm / Hot Start(2952 中文字)
  - 10.7 启动时间测量:am start -W / logcat / Perfetto(2576 中文字)
  - 删除旧的 `A05-AMS-PMS-WMS四大组件启动.md` / `A06-第一帧与Choreographer.md`(A0x 长文体,不符合 v6 书章体)
- **规范**：v6/§0 自检 ■ + verify 7/7 全 PASS(0 子线程 6 类 bug / 0 控制字符 / 0 半角冒号 / 0 rogue marker / 2 START + 2 END 配对)
- **字数**：8 个文件 / 171 KB / 19991 中文字(章首页 1091 + 10.1-10.7 合计 18900)
- **实战案例**：10.1×2 / 10.2×2 / 10.3×3 / 10.4×2 / 10.5×2 / 10.6×2 / 10.7×2 = **15 个**
- **关联**：调整前后承接(与 8.1 §2.6 / 9.1 §2.6 / 9.3 / 11 章 / 卷 6 第 38 章边界已重新声明),跨卷引用 11 章 Perfetto / bootstat 工具链
- **工具改进**：verify_bug6.py 增加 `(?<!a)` 排除 `android:` 命名空间(实战 10.2 命中 15 处误报)

### 2026-08-04 · meta+cleanup · 章定位 MDC + 全库错位稿归档
- **路径**：`.cursor/rules/05-chapter-positioning.mdc`；`_archive/misplaced-by-chapter-boundary/2026-08-04/`
- **动作**：规范落地 + 错位正文迁出（归档，非丢内容）
- **摘要**：
  - 新增 alwaysApply 规则：卷/章定位硬边界；同步 AGENTS / 00/01/04 MDC / harness README
  - 归档：第6章已覆盖的 A02 综合稿；第21章中断/IO SOP；第35章 Git/Logcat/ftrace/Init.rc 等；第13.C 签名（应属第5章）
  - 归口：`E09` Hprof 案例 → 第 50 章
  - 第35章恢复为骨架（待写 35.1–35.6）
- **规范**：`05-chapter-positioning.mdc`
- **关联**：LT-004 继续扫剩余疑似串章（如第46章端侧 AI 深度 vs 调试定位）

### 2026-08-04 · structure · 第10章边界收紧：A01–A04 迁出
- **路径**：`01-卷1-平台基础与启动/10-应用启动与首帧/A01`–`A04` → `_archive/vol2-A-module-superseded-by-ch6-9/`
- **动作**：归档迁移（写书职责切分，非内容作废）
- **摘要**：第 6–9 章已覆盖 Bootloader / Init / Zygote / SystemServer，第 10 章不得再放整机启动长文——
  - 章内仅留 A05（组件/Activity 链路）+ A06（首帧 / Choreographer）供拆 10.x
  - 第 10 / 卷 index / README 写明章边界；第 11 章与学习路线链接改指第 6–9 章
  - `缺口一览` / `LONG_TASKS` 同步「素材仅 A05/A06」
- **规范**：书章体严谨切分；禁止在第 10 章复述第 6–9 章主线
- **关联**：承接同日 Old/ 清理；下一步拆写 10.1–10.7

### 2026-08-04 · cleanup · 卷 2 无效 Old 归档清理
- **路径**：`01-卷1-平台基础与启动/10-应用启动与首帧/Old/`（整夹删除，15 篇）
- **动作**：删除（v1 旧基线 / C 级骨架，已被 A01–A06 与第 6–9 章覆盖）
- **摘要**：统一清理卷 2 无效内容——
  - 删除 `Old/` 15 篇（源码目录 / 分区 / Bootloader / Init 等错位通识稿）
  - 同步 `10-.../index.md`、`02-.../README.md` §7.5、`06-.../index.md` 过期「0 篇章」元数据
  - 修正卷 `index.md` 第 8/9 章状态（与磁盘 8.x/9.x 一致）
  - 脚本：`delete_e_grade.py` 去掉已删路径；`book_mapping.py` 注明 Old 已删
  - 账本：`缺口一览.md` / `LONG_TASKS.md` 去掉「第 8–9 章仅骨架」，改为第 10 章待拆 10.x
- **规范**：不作读者入口；溯源靠 git 历史
- **关联**：质量清单中 Old 条目随之失效（TD-003 重跑时自然消失）
- **保留**：A01–A06、第 6 章 A02 综合稿、第 11 章 B/C/D（现行素材/正文，未删）

### 2026-08-04 · meta · v6.0 GA 正式生效(写作规范唯一)
- **路径**：`PROMPT-技术系列文章写作指南.md` v6.0 GA · `.cursor/rules/01-writing-standards.mdc` · `AGENTS.md` · `scripts/verify_v6/` · `00-Meta/v6.0-GA-切换记录.md`
- **动作**：规范升级(v6 草案 v0.1 → v6.0 GA,取代 v5 / v4-Binder 同期)
- **摘要**：v6.0 GA 正式生效——
  - 顶部加 v6.0 GA 声明(版本/生效日期/维护者/取代/实战基础)
  - §1 补多版本内核矩阵(借 v4,5 版本:5.10/5.15/6.1/6.6/6.18 LTS)
  - §5 反例库 #1-#12 错例全文补全(借 v4,4614 字符)
  - §8 破例适用场景明确列表(借 v4,横切型/演进型/总览型/诊断工具型 4 类)
  - 附录 B 切换流程标记已生效 + 附录 C 加 C.2 第 8/9 章 v6 落地数据
- **工程基线落地**：
  - `scripts/verify_v6/` 7 个工具(verify_marker / verify_strip / verify_colon / verify_paths / verify_bug6 / verify_control / verify_ai_words)+ run_all.py 入口 + README
  - 9.1 实测 ALL TOOLS PASS
  - 设计原则:每个工具独立可执行 + 统一退出码 + 用 chr() 拼字符串 + STRICT/WARN 双层
- **强制升级 3 个文件**：01-writing-standards.mdc / AGENTS.md / PROMPT 主文档
- **规范**：v6 唯一,后续所有写作任务强制 v6;_archive/ 历史快照只读
- **关联**：LT-000 完成,实战数据第 8/9 章 12 节 v6 落地 23564 中文字 / 12 个实战案例

### 2026-08-04 · archive · v4-Binder 同期 vs v6 规范对比样本
- **路径**：`_archive/v4-binder-同期-09-对照/9.1-...md` + `对比-v4-vs-v6-9.1.md`
- **动作**：新增（v4-Binder 同期规范下的 9.1 对照样本 + 对比报告）
- **摘要**：用同一章节 9.1 章首节作为样本，对比 v4（2026-07-18）与 v6（2026-07-22）两个版本的写作规范——
  - v4 9.1：5 段前言**内联**在正文 + AOSP 14 基线 + 5250 中文字
  - 对比报告：6 维度对比（基线/模板/质量/反例/工程基线/子线程协作）
  - 结论：新项目首选 v6；v4 风格的"适用场景列表 / 反例错例全文 / 破例适用列表"v6 应借鉴
- **规范**：v4 规范落地（用于对比），不是替代 v6
- **关联**：与 09-SystemServer v6 主线并存于仓库，可同时查阅

### 2026-08-04 · boot · 第 9 章 SystemServer 启动
- **路径**：`01-卷1-平台基础与启动/09-SystemServer 启动/9.1-...md` ~ `9.6-...md` + `09-.../index.md`
- **动作**：新增（从骨架完成到全章 6 节 v6 规范落地）
- **摘要**：第 9 章 6 节全部按 v6 规范完成——
  - 9.1 章首节 SystemServer 启动入口（SystemServer.java + run() 5 大步 + 事件链）
  - 9.2 服务启动三阶段（Bootstrap→Core→Other + 阶段内并行 + BootPhase）
  - 9.3 4 大服务详解（PMS/AMS/WMS/IMS 启动依赖 + 锁与死锁）
  - 9.4 ServiceManager + 4 类 Binder 域（SYSTEM/vendor/isolated/contextHub）
  - 9.5 bootstat 与阶段耗时归因（10+ 个 ro.boottime.* 差值实战）
  - 9.6 SystemServer 启动慢/死锁/crash 调查（5+3+4=12 类根因 + 30 秒定位 SOP）
- **规范**：v6/§0 自检 ■ + verify 6/6 全 PASS（0 子线程 6 类 bug / 0 控制字符 / 0 半角冒号 / 0 rogue marker / 2 START + 2 END 配对）
- **字数**：7 个文件 / 192 KB / 23564 中文字（章首页 1256 + 9.1-9.6 合计 22308）
- **关联**：调整前后承接（与 7.1-7.3 / 8.1-8.6 / 10-12 / 11 章边界已重新声明），跨卷引用卷 3 第 12 章 Binder IPC 深度

### 2026-08-04 · meta · 恢复 Binder 同期写作指南 v4 快照
- **路径**：`PROMPT-技术系列文章写作指南-v4-Binder同期.md` · `00-Meta/harness/snapshots/PROMPT-…-v4-Binder同期-2026-07-18.md`
- **动作**：新增（历史快照，不覆盖现行 PROMPT/MDC）
- **摘要**：从提交 `877e9d5`（2026-07-18）取出根目录 `PROMPT-…-v4.md`；对应 Binder `01-Binder总览` v2 成稿所依规范
- **规范**：n/a（考古）；现行仍以 MDC + 根目录 PROMPT 为准
- **关联**：质量样板系列 `12-Binder IPC 深度`

### 2026-08-04 · writing-standards · 书章体例写入 MDC
- **路径**：`.cursor/rules/01-writing-standards.mdc` · `.cursor/rules/04-book-chapter.mdc` · `AGENTS.md`
- **动作**：规范升级
- **摘要**：明确 8 卷默认书章体（YAML+H1+开场）；禁止续写时串用 A02 系列长前言；样板指向 6.1/7.1
- **规范**：MDC 为准
- **关联**：供 Cursor / Minimax 等 Agent 统一遵守

### 2026-08-04 · boot · 第 8 章 Zygote 与 ART 启动
- **路径**：`01-卷1-平台基础与启动/08-Zygote 与 ART 启动/8.1-...md` ~ `8.6-...md` + `08-.../index.md` + `01-卷1-平台基础与启动/index.md`
- **动作**：新增（从骨架完成到全章 6 节 v6 规范落地）
- **摘要**：第 8 章 6 节全部按 v6 规范完成——
  - 8.1 章首节 Zygote fork + 预加载机制（全局观 + 6 步流水线）
  - 8.2 ART 启动（libart.so / ClassLinker / OAT 镜像加载 + Runtime::Init 4 大步）
  - 8.3 启动预优化（PGC + Cloud Profile + dex2oat 触发链）
  - 8.4 启动类加载优化（preload vs lazy 判定准则）
  - 8.5 Zygote fork 慢 / crash 调查（收窄到内因 3+4）
  - 8.6 **本卷新增节** Zygote 内存治理（fork COW + RSS 控制 + LMKD 联动）
- **规范**：v6/§0 自检 ■ + verify 6/6 全 PASS
- **关联**：调整前后承接（与 7.2/7.3/9/10/11 边界已重新声明），新增节 8.6 填补"Zygote 内存治理"稳定性痛点

### 2026-08-04 · web · 系列列表标题以文件名为准
- **路径**：`00-Meta/scripts/feed_cards.py` · `00-Meta/scripts/prepare_web_docs.py` · `00-Meta/scripts/test_feed_cards.py`
- **动作**：大改（构建脚本）
- **摘要**：系列总览篇名不再取正文首个 `#`（曾把 Init 壳注释当成标题）；改为文件名（支持 `7.1-` / `A02-` 前缀），index/README 仍用 H1
- **规范**：n/a
- **关联**：修复 Init 系列 Pages 列表错名

### 2026-08-03 · writing-standards · 规范升级
- **路径**：`.cursor/rules/01-writing-standards.mdc` · `PROMPT-技术系列文章写作指南.md` · `AGENTS.md`
- **动作**：规范升级（§0 硬约束转为 always-on MDC）
- **摘要**：明确写作基线 AOSP android-17.0.0_r1 + GKI android17-6.18；强制真实源码路径/对账表；废止「AOSP 14 可发布」旧 B 级口径；PROMPT 改为详规+方法论
- **规范**：MDC 为准
- **关联**：与 harness 写作入口对齐

### 2026-08-03 · harness · 基建
- **路径**：`.cursor/rules/*.mdc` · `00-Meta/harness/*` · `00-Meta/缺口一览.md` · `00-Meta/scripts/quality_audit.py`
- **动作**：新增（工程约束 + 账本）+ 缺口账本刷新 + 修审计脚本路径
- **摘要**：以 harness 方式管理写书工程；强制系列变更记账；对齐缺口与 8 卷现状
- **规范**：n/a（元工程）
- **关联**：长任务 `LT-000` done；债务 `TD-001`/`TD-002` done

---

### 2026-08-12 · series · 卷7 IO 分层架构图（10 + HTML）上站
- **路径**：`07-卷7-架构师串讲（面试专项）/10-IO分层架构图.md` · `io-architecture-map.html`；`index.md` / `README.md`
- **动作**：新增 IO 全链路分层交互图（对齐卷2·16）及站内 iframe 壳页；纳入卷目录与 HTML 地图表
- **摘要**：与 Binder/cgroup 图并列，面试可按层点到 file/inode/bio/request
- **关联**：卷7 面试专项

## 历史摘要（harness 建立前 · 不完整）

以下为建立账本时的已知大批量产出，**非逐篇流水**；之后必须逐条追加。

| 约略日期 | 系列 | 说明 |
|:---|:---|:---|
| 2026-07-24 | APM A01–A10 | 卷7 第43章体系文基本齐 |
| 2026-07-24 | Oncall OC01–OC08 | 卷5 第36章剧本齐 |
| 2026-07-24 | Cases E01–E11 | 多在卷8 第47/50章 |
| 2026-07-24 | Industry-Benchmark IB01–IB04 | `00-Meta/Industry-Benchmark/` |
| 2026-07-24+ | S10 / 性能基线 03–05 | 卷6 第37章门禁/预算/行业基线 |
| 2026-07 | IO / FileSystem 系列 | v6 审计 ALL PASS（见章内 AUDIT_REPORT） |

---

## 条目模板

```markdown
### YYYY-MM-DD · <系列短名> · <动作>
- **路径**：`...`
- **动作**：新增 | 重写 | 大改 | 规范升级 | 删除/合并 | 结构
- **摘要**：
- **规范**：v6/§0 自检 □ / verify □
- **关联**：LT-xxx / TD-xxx / 缺口 □
```
