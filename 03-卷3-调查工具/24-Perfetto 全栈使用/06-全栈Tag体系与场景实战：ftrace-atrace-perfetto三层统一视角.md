# 06 全栈 Tag 体系与场景实战:ftrace-atrace-perfetto 三层统一视角

> **本篇定位**:系列第 6 篇(横向索引 + 场景实战)。本篇不替代 01~05 的任何一篇,只把散落在各篇的 tag / data source **集中索引化** + **场景化**——读完你能回答"遇到 X 场景,该开哪些 ftrace events / atrace tags / Perfetto data sources"。
>
> **强依赖**:必须先读 [01-Perfetto 系统总览与架构设计](01-Perfetto系统总览与架构设计.md) 理解三层架构,否则后文会读不懂"data source"和"traced"是什么。
>
> **衔接去**:本篇是**横向收口**,没有"下一篇"。读完后建议返回 [04-Perfetto 定制化实战](04-Perfetto定制化实战:ANR后自动抓取trace.md) 复习 TraceConfig 完整模板,或去卷 4 症状篇看 tag 怎么在具体症状中应用。
>
> **不重复内容**:本篇**不讲**:
> - Perfetto 三层架构(Producer / traced / Consumer)— 见 [01 §3]
> - ftrace 本身的语法(`trace-cmd record` / `echo 1 > tracing_on`)— 见 [01 §6.1]
> - trace 判读基础(SQL 入门、Slicing)— 见 [02 §4]
> - Perfetto 演进方向 — 见 [05]
>
> **基线**:AOSP `android-17.0.0_r1` + Linux `android17-6.18` (GKI) + Perfetto upstream `v45+`
> **风格**:源码密度 ~8%,以架构师视角的"选型 + 治理"为主,速查表放附录 A
> **目录位置**:`Android_Framework/Perfetto/`
> **上一篇**:[05-Perfetto 演进与 Google 未来规划](05-Perfetto演进与Google未来规划.md)

---

## 目录

- [1. 三层 tag 体系总览:架构师视角的设计哲学](#1-三层-tag-体系总览架构师视角的设计哲学)
- [2. 架构师视角:tag 选型决策框架](#2-架构师视角tag-选型决策框架)
- [3. 典型业务场景实战](#3-典型业务场景实战)
- [4. tag 体系治理框架](#4-tag-体系治理框架架构师专属)
- [5. 总结](#5-总结)
- [附录 A:全栈 Tag 索引(ftrace + atrace + Perfetto 三表合一)](#附录-a全栈-tag-索引ftrace--atrace--perfetto-三表合一)
- [附录 B:源码路径对账表](#附录-b源码路径对账表)
- [附录 C:量化数据自检表](#附录-c量化数据自检表)
- [附录 D:工程基线表](#附录-d工程基线表)

---

## 1. 三层 tag 体系总览:架构师视角的设计哲学

### 1.1 一个线上案例:三层视角缺失的"盲人摸象"

**线上场景**:2025-12 某旗舰(代号 A17,基于 AOSP 17.0.0_r1 二次开发)出现一例随机 OOM,Perfetto trace 完整(60s buffer,15 个 data source),但 trace 处理器里搜不到任何 cgroup 内存压力相关事件。工程师查了 1 小时后,回退用 `cat /proc/vmstat` + `dmesg -T | grep -i oom` 才定位到是 `memory.high` 触发 cgroup 异步 reclaim 链上的同步回收压力。

**根因**:Perfetto 的 `linux.ftrace` data source 默认**只启用高频 sched / irq / Block events**,**cgroup `memory` 子系统的 events 不在默认开列表里**——必须显式开 `ftrace_events: "cgroup:*"` 或具体子项。atrace 也只覆盖了 `gfx`、`sched`、`view` 这几个用户态常用 tag,**cgroup memory events 不在 atrace tag 列表里**。

**三位工程师的三种看法**(架构师视角的特别之处):
- **应用工程师**:`adb logcat -d -s ActivityManager:I` 看到 `Killing XXX to free memory`,**结论是"LMKD 杀了进程"**。
- **平台工程师**:`dmesg -T | grep -i oom` 看到 `oom-kill: ... memory cgroup out of memory`,**结论是"cgroup OOM"**。
- **架构师**:三种视角的链路是 `App memory growth → cgroup memory.high breach → direct reclaim stall → LMKD kill`,**架构师要回答"为什么 memory.high 触发后 reclaim 不够快"**。

**架构师视角的独特价值**:不在于"看到哪个事件"(那是工程师的事),而在于"把三个层级的数据**串成一张图**,定位到底哪一层是 bottleneck"。

### 1.2 追溯:为什么 Android 的 tracing 体系演化成"三层"结构

**第一代(2007~2014):ftrace 一统天下**——Linux 内核自带,1000+ events,无用户态封装。**痛点**:Android 应用开发者要写 kernel 脚本才能看自己 App 的渲染,门槛极高。

**第二代(2014~2018):atrace 出现**——Google 在 `frameworks/native/cmds/atrace/atrace.cpp` 写了**用户态标签聚合层**,30+ tag 把"应用层事件"和"内核事件"在同一时间线展示。**痛点**:tag 列表写死,扩展性差;buffer size 固定 1MB,长时抓取不够;只能顺序看,不能 SQL 查。

**第三代(2018~2024):systrace HTML 化**——systrace 把 atrace 输出转成 HTML 静态图。**痛点**:每次只能看一段,不能跨段关联;HTML 体积大,传输不便;长链路分析靠"拼图"。

**第四代(2019~至今):Perfetto**——Google 重写底层,引入 `traced` 守护进程 + protobuf 数据流 + Trace Processor SQL 查询。**架构师视角的设计哲学**:
- **解耦**:`Producer` 写数据,`Consumer` 读数据,`traced` 中转,三方各管一摊
- **可扩展**:TraceConfig protobuf 让厂商加自定义 data source 不改主框架
- **可编程**:SQL 查询让"如何看"也变成"代码",不再被工具 UI 限制
- **统一封装**:Perfetto data source 重新定义 category,**让 atrace tag 也成为 Perfetto 的子集**(通过 `track_event` 兼容)

**架构师的关键认知**:**Perfetto 不是 atrace 的替代,而是 atrace 所在的那一层(ftrace 底层)的上层抽象**。这三层是"洋葱",内核事件是洋葱心,Perfetto data source 是洋葱外层。

### 1.3 三层关系图:洋葱模型

```
                上层(外层):Perfetto data sources(20+ 官方 source)
                  ── 通过 traced 守护进程 + TraceConfig protobuf 声明
                  ── 面向"如何看"的灵活抽象:可编程、可 SQL、可扩展
                                       │
                  │ 内部最终都走 linux.ftrace 这一条路
                                       ▼
                中层:atrace tags(30+ 官方 tag)
                  ── 用户态工具,面向"应用层开发者":ActivityManager / Input / ...
                  ── 内部把 tag 翻译成 ftrace event 集合(TRACK_EVENT_MAP)
                                       │
                  │ 每个 atrace tag 对应一个 ftrace event 子集
                                       ▼
                内层:ftrace raw events(1000+ 内核事件)
                  ── 内核 tracepoint,kprobe,uprobe 三类来源
                  ── 洋葱心:没有它,外两层都不存在
```

**洋葱 vs 金字塔**:你可能以为这是"金字塔"(ftrace 在底,Perfetto 在顶),**错**——它是"洋葱":ftrace 是洋葱心,**没有 atrace / Perfetto 它照样工作**(内核自己用 ftrace debug);**没有 ftrace,atrace / Perfetto 都无法工作**(因为它们最终都调到 ftrace)。

**架构师的三层边界认知**:
- **ftrace 边界**:内核态,raw events 1000+,无用户态聚合,buffer 在内核 ring buffer
- **atrace 边界**:用户态命令,把"应用层感兴趣的"事件聚合成 30+ tag,**只覆盖高频常用 20% 场景**
- **Perfetto 边界**:守护进程 + protobuf,提供"可编程 + 可扩展 + 可 SQL"能力,**封装但不掩盖底层 ftrace**(`linux.ftrace` data source 把 ftrace 全部事件透出来)

### 1.4 架构师关心的 4 个核心问题

| 问题 | 工程师的回答 | 架构师的回答 |
|------|------------|------------|
| **tag 该开哪些?** | "我试一下,看 trace 里有啥" | "先用决策树定位子系统,再开最小事件集" |
| **性能开销怎么控?** | "buffer 开大点" | "buffer size × events count × context switch 是乘性,不是加性" |
| **跨平台怎么一致?** | "用同一个 config" | "厂商 GKI 分支差异,需要 vendor hook 抽象层" |
| **如何治理?** | "出问题再开 trace" | "tag 标准化 + 灰度开关 + 平台分布监控" |

**本篇后续结构**:
- §2 讲"架构师如何做选型"(决策框架 + 性能乘性)
- §3 讲"6 个典型场景下,架构师如何归因 + 选 tag"
- §4 讲"tag 体系的治理框架"(标准化 / 性能 / 跨平台 / 可观测)
- 附录 A 是"全栈 Tag 索引"(ftrace + atrace + Perfetto 三表合一),**作为参考,不在正文展开**

### 1.5 关键认知(架构师要刻在脑子里)

1. **三层是洋葱,不是金字塔**——没有 ftrace,其他两层都不存在;Perfetto 是"看 ftrace 的新方式",不是"取代 ftrace"
2. **atrace tag 是"预制菜单"**——它只覆盖 20% 高频场景;剩下 80% 要回到 ftrace
3. **Perfetto data source 是"可编程菜单"**——你写 TraceConfig 就是在编程;用得好 = 把菜单"按场景打包"
4. **性能开销是"乘性"**——buffer × events × context switch 三者乘起来,不是加起来
5. **架构师的价值是"跨层串图"**——把 logcat / dmesg / ftrace / atrace / perfetto 在一张时间线对齐,定位 bottleneck

---

## 2. 架构师视角:tag 选型决策框架

### 2.1 第一性原则:你要看的现象,在哪一层产生?

架构师选 tag 的第一步不是"开哪些 event",而是**回答"现象在哪一层产生"**。三层对应四类现象:

| 现象层 | 典型现象 | 对应 tag 层 |
|--------|---------|-----------|
| **应用层 (App)** | UI 卡顿 / 业务逻辑慢 / 自定义埋点 | `track_event` category(自定义) |
| **Framework 层** | AMS / WMS / Input / SystemServer 主线程 | atrace tags:`am` `view` `wm` `input` `ss` |
| **Native 层** | 渲染线程 / 音频 / 摄像头 / 媒体 | atrace tags:`gfx` `audio` `camera` `media` |
| **Kernel 层** | 调度 / IO / 内存 / 中断 / Binder 内核 | ftrace raw events(必要时回退 ftrace-only) |

**关键认知**:80% 现象在 Framework / Native 层,**atrace + Perfetto 顶层就够**;剩下 20% 在 Kernel 层(cgroup OOM / kswapd / writeback / binder 内核),**必须回退到 ftrace 底层**。

### 2.2 选型决策树

```
                    现象是什么?
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
    App 业务逻辑    Framework 主线程   Native 渲染/媒体
        │               │               │
        ▼               ▼               ▼
   track_event      atrace tags      atrace tags
   (自定义 category)  am/view/wm/      gfx/audio/camera
                     input/ss         /media
        │               │               │
        └───────────────┼───────────────┘
                        │
                        ▼
                是否抓到根因?
                        │
        ┌──────否────────┼────────是──────┐
        ▼                              ▼
   回退到 ftrace 底层              总结 case 入库
   (kernel 子系统定位)
        │
        ▼
   ┌────┴────┬────┬────┬────┐
   ▼         ▼    ▼    ▼    ▼
  调度      IO   内存  中断  Binder
  sched_*  block cgroup irq_ binder_*
  trace-cmd rq_*  kmem_ handler  _transaction
   record   mmc_* vmscan softirq _transaction_*
            f2fs_ mm_   workqueue_  failed
            dm_*  vmscan  _*
```

**决策路径示例**:线上 ANR → 主线程阻塞 → 打开 `am` + `view` + `input` + `ss` tag → trace 显示 Binder 调用卡住 → 进一步开 `binder_transaction` + `sched_blocked_reason` → 定位到 binder 内核驱动 wait queue 上。

### 2.3 性能开销的"乘性"公式

性能开销不是"加性",而是"乘性":

```
总开销 ≈ buffer_size × events_count × context_switch_rate × event_payload_size
```

- **buffer_size**:内核 ring buffer 大小(默认 1MB,长时抓取调到 8-16MB)
- **events_count**:启用的 ftrace events 数(每个事件一条 record)
- **context_switch_rate**:每秒上下文切换次数(高频 events × 高频进程 = 爆炸)
- **event_payload_size**:每条 record 的 payload(平均 50-200 字节,部分事件如 `block_rq` 带大量字段,可达 1KB+)

**架构师的"乘法心法"**:
- 启用 N 个 events 不是 +N 倍开销,而是 ×N 倍
- buffer 翻倍,长 trace 翻倍(但 24h 不一定,可能 event rate 不变)
- 真实线上实测:开 `sched` 全集 5min trace ≈ 100MB buffer,设备温度升 2-3°C

**§3 6 场景实战会给出"每个场景的最小事件集"**(架构师的"少即是多"原则)。

### 2.4 跨层一致性的"洋葱皮"原则

厂商差异 / GKI 分支 / 设备特定行为,如何保证 tag 一致性?

**洋葱皮原则**:**外层依赖内层,内层不感知外层**——
- **ftrace(内核)**:不变,所有 GKI 分支都一致(android17-6.18 锁版)
- **atrace(userspace)**:vendor 可以 patch `frameworks/native/cmds/atrace` 加 OEM tag
- **Perfetto**:vendor 可以加 custom data source(通过 `vendor/*` namespace,如 `vendor.qti.latency`)

**架构师要做的事**:
1. **基线事件集**用 AOSP 上游版,锁版本(`android-17.0.0_r1`)
2. **OEM 扩展**通过 vendor hook / OEM data source 隔离,**不进 AOSP 主线**
3. **跨平台 case 库**按"基线事件 + OEM 扩展"分两栏,看到事件缺失时立即识别"是 bug 还是 OEM 差异"
4. **内核升级**跟踪 GKI 6.18 的 tracepoint 变化(`/sys/kernel/debug/tracing/available_events` 在不同内核版本可能增减)

### 2.5 选型决策速查表

| 场景 | 必开 ftrace events | 必开 atrace tags | 必开 Perfetto data sources |
|------|-------------------|----------------|---------------------------|
| ANR | `sched:*` `sched_blocked_reason` `binder:*` | `am` `view` `input` `ss` | `linux.ftrace` + `track_event` + `android.process_stats` |
| 冷启动 | `sched:*` `workqueue:*` | `am` `ss` `view` `wm` | `linux.ftrace` + `track_event` + `android.process_stats` |
| 渲染卡顿 | `sched:*` `irq:*` | `gfx` `view` `input` | `linux.ftrace` + `android.surfaceflinger` + `track_event` |
| IO 卡顿 | `block:*` `mmc:*` `f2fs:*` | `disk` | `linux.ftrace` + `android.process_stats` |
| 内存治理 | `vmscan/mm_vmscan_*` `cgroup/kmem_*` `kmem:*` | `memreclaim` | `linux.ftrace` + `android.process_stats` + `android.heapprofd` |
| 输入延迟 | `sched:*` `irq:*` | `input` `view` | `linux.ftrace` + `track_event` |

**速查表只列"必开最小集",§3 6 场景实战会展开"为什么这些 + 完整 TraceConfig 模板"**。
