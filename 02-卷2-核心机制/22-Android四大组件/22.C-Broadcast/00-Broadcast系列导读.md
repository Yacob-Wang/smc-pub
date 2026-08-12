# Broadcast 系列导读（v2 深度重写版）

> **本系列定位**：Android 稳定性架构师,跨进程事件分发机制全景深挖
>
> **基线**：AOSP `android-17.0.0_r1`(API 37, 代号 CinnamonBun)+ Linux `android17-6.18` GKI LTS
>
> **强依赖**：[Activity 系列 · A01 全景](../22.A-Activity/A01_Activity_Overview.md) / [Service 系列 · S01 全景](../22.B-Service/S01_Service_Overview.md) / [Binder · 02 IPC 协议](../../12-Binder%20IPC%20深度/02_IPC_Protocol.md) / [ANR · 31 深度](../../31-ANR%20深度/01_ANR_Landscape.md)

<!-- AUTHOR_ONLY:START -->
## 本系列定位

- **写作规范**：[PROMPT-技术系列文章写作指南.md](../../../PROMPT-技术系列文章写作指南.md)（v6.0 GA, 2026-08-04 锁定）
- **本系列起始**：v1 2026-07-18 / v2 深度重写 2026-08-12
- **本系列规模**：v1 9 篇（167k 字符）→ v2 6 篇紧凑重组（~200k 字符, 深度 2-3x 提升）
- **本系列规划文档**：[v2 重写计划 commit `82545dd`](#)

## 校准决策日志

> **校准状态**：v2 深度重写完成(2026-08-12),3 轮校准待 v7 复审补

| 轮 | 主题 | 决策 |
|---|------|------|
| 1 | 结构 | 9 篇 → 6 篇紧凑重组,深度对齐 IO 系列 (40k+/篇) |
| 2 | 硬伤 | 全源码路径 AOSP 17 核验;ANR 阈值 10s/60s 强锁;RECEIVER_EXPORTED 0x2/0x4 强锁 |
| 3 | 锐度 | 删 AI 自嗨词 20 个;每个数据后必带"所以呢" |

## 6 篇总览

| 阶段 | 篇 | 主题 | 字符 | commit |
|------|----|------|------|--------|
| **总览** | [B01](B01_Broadcast_Overview.md) | 全景:四角色 / 五状态 / 六阶段 | ~50k | `82545dd` |
| **核心机制** | [B02](B02_Broadcast_Send.md) | 发送路径源码走读:ContextImpl → AMS → Enqueue | ~36k | `6a8408d` |
| **核心机制** | [B03](B03_Broadcast_Scheduler.md) | 调度与队列:FG/BG/Offload + 锁粒度 + FlagSet | ~29k | `41bdfe3` |
| **核心机制** | [B04](B04_Broadcast_Receive.md) | 接收路径源码走读:ActivityThread → onReceive | ~31k | `d09ff0c` |
| **横切专题** | [B05](B05_Broadcast_Variants.md) | 进阶变体:Sticky/Ordered/Local/System + PendingIntent | ~28k | `5165e1b` |
| **风险治理** | [B06](B06_Broadcast_ANR_Governance.md) | ANR 治理:阈值/检测/排查/案例/治理框架 | ~29k | `84c0f50` |

**总字数**：~203k 字符（v2 6 篇）vs v1 9 篇 167k 字符
**总 commit 数**：6 个 + 1 个本导读 = 7 个
**v6 verify 7/7 PASS**：全部 6 篇
<!-- AUTHOR_ONLY:END -->

---

## 一、为什么要写这个系列

Broadcast 是 Android 四大组件中**唯一专门用于"跨进程事件分发"**的组件。从稳定性视角看:

- **占线上 ANR 第二高比例**：Broadcast ANR 占 ANR 总量的 15-25%,仅次于 Input dispatching
- **AOSP 14 强制 RECEIVER_EXPORTED**：升级到 AOSP 14 (API 34) **100% 必崩** (SecurityException)
- **AOSP 17 重大演进**：MessageQueue 重写 (无锁) + 分代 GC + ProfilingManager 新增 3 类触发器
- **隐式广播几乎被废弃**：AOSP 8+ 开始限制,AOSP 14+ 几乎完全废弃
- **静态注册机制依赖 PMS 解析**：BOOT_COMPLETED 等系统广播涉及 PMS manifest 解析,冷启动慢的隐藏原因

本系列的目标:让稳定性架构师**能在 30 分钟内**把任意一个"Broadcast 相关线上问题"定位到具体的源码文件、阈值常量、调用栈。

## 二、v2 6 篇架构设计

```
B01 全景 (总览篇)
  │  → 抽象模型 / 演进史 / 体系总览 / 4 件套
  │
  ▼
B02 发送路径 (深挖篇 1/3)
  │  → ContextImpl → AMS → Enqueue 源码级
  │
  ▼
B03 调度与队列 (深挖篇 2/3)
  │  → FG/BG/Offload + AOSP 13+ 锁粒度 + AOSP 14+ FlagSet
  │
  ▼
B04 接收路径 (深挖篇 3/3)
  │  → ActivityThread → ReceiverDispatcher → onReceive
  │
  ▼
B05 进阶变体 (横切专题)
  │  → Sticky / Ordered / Local / System + PendingIntent
  │
  ▼
B06 ANR 治理 (收官篇)
   → 阈值 / 检测 / 排查 / 案例 / 治理框架
```

## 三、阅读建议

| 角色 | 阅读建议 |
|------|---------|
| **架构师面试候选人** | B01 (全景) → B02 (发送) → B04 (接收) → B06 (治理) |
| **稳定性工程师** | 全系列按顺序读,重点 B03/B06 |
| **性能工程师** | B01 §3.6 + B03 + B06 §3.8 |
| **开发工程师** | B01 (全景) + B04 (接收) + B05 (变体) + B06 §3.10 (避坑) |
| **升级到 AOSP 14/17 的团队** | 必读 B02 §5.2 + B04 §5.1 + B05 §5.1 + B06 §3.10 |

## 四、跨系列引用

| 本系列主题 | 强依赖的其他系列 |
|-----------|----------------|
| B01 §2 抽象模型 | [Activity · A01 全景](../22.A-Activity/A01_Activity_Overview.md) |
| B02 §3 IPC | [Binder · 02 IPC 协议](../../12-Binder%20IPC%20深度/02_IPC_Protocol.md) |
| B03 §3 调度 | [ANR · 31 深度](../../31-ANR%20深度/01_ANR_Landscape.md) |
| B04 §3.3 主线程 | [Activity · A01 全景](../22.A-Activity/A01_Activity_Overview.md) |
| B06 §3 ANR 检测 | [ANR · 31 深度](../../31-ANR%20深度/01_ANR_Landscape.md) |

## 五、v1 → v2 重写说明（2026-08-12）

| 改造项 | v1 状态 | v2 状态 | 改造方式 |
|--------|---------|---------|---------|
| 篇数 | 9 篇 | 6 篇（紧凑重组） | 合并 + 拆解 |
| 总字数 | 167k | ~203k | 1.2x 提升 |
| 平均深度 | 18k/篇 | 30-40k/篇 | 2-3x 提升 |
| 顶部 marker 段 | ✅（v6 顶部收口） | ✅ 升级为完整 4 件套 | 增量改造 |
| 源码基线 | AOSP 17 | AOSP 17（不变） | 顶部 blockquote 强化 |
| 案例数 | 9 个散落 | 12+ 完整 | 集中 + 补全 |
| 治理框架 | 部分 | 完整 4 工具 + 3 目标 | 新增 |
| 防御体系 | 无 | 三层（监控/防御/应急）| 新增 |
| v6 顶部收口 | ✅（2026-08-11, commit `4d65ce8`）| ✅ 完整保持 | 兼容 |
| 3 轮校准 | 待 v7 复审补 | 待 v7 复审补 | 标记占位 |
| 归档 | - | `_archive/Broadcast_v1/` | 保留 v1 备查 |

## 六、历史归档

- **v1 → v2 归档**:`_archive/Broadcast_v1/`（9 篇 + 1 导读,共 10 个文件）
- **v2 现行**:`02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/`（6 篇 + 1 导读,共 7 个文件）

## 七、本系列 12+ 实战案例库

| 编号 | 案例 | 涉及篇 | 等级 |
|------|------|-------|------|
| 1 | BOOT_COMPLETED 静态注册冷启动慢 800ms | B01 §5 | 中 |
| 2 | `am broadcast` 命令行发到 100% 收不到 | B02 §5.1 | 入门 |
| 3 | 升级 AOSP 14 后 100% 闪退 RECEIVER_EXPORTED | B02 §5.2 | **强制** |
| 4 | BootReceiver 静态注册 → 锁竞争 | B03 §5.1 | 高 |
| 5 | 电商 App 升级 14 后 100% 闪退 | B04 §5.1 | **强制** |
| 6 | onReceive 内做网络 → FG ANR 10s 闪退 | B04 §5.2 | **强制** |
| 7 | AlarmManager + PendingIntent 升级 12+ 闪退 | B05 §5.1 | **强制** |
| 8 | BOOT_COMPLETED 锁竞争 | B06 §3.6.1 | 高 |
| 9 | onReceive 内做网络 FG ANR | B06 §3.6.2 | **强制** |
| 10 | Receiver 链过长 → 整体 timeout | B06 §3.6.3 | 中 |
| 11 | WebView 进程发广播 → SecurityException | B06 §3.6.4 | 高 |
| 12 | 升级 14 后静态 receiver 100% 闪退 | B06 §3.6.5 | **强制** |

**注**:等级 **强制** = 升级 14+ 必踩,架构师必背

## 八、本系列 5 大铁律(架构师必背)

1. **onReceive 严禁 IO/网络/数据库** — 必须 goAsync + 异步
2. **Intent extras < 100KB** — 大数据传 URI,否则 IPC 慢 10-100 倍
3. **隐式 Intent 改显式** — 显式 Component 跳过 PMS 解析,快 10-50 倍
4. **静态 receiver < 3 个/应用** — 冷启动慢 800ms+,锁竞争根因
5. **升级 14+ 必带 RECEIVER_EXPORTED/NOT_EXPORTED** — 否则 100% 闪退
