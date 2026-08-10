# 22 · Android 四大组件

> **基线**：AOSP ndroid-17.0.0_r1（API 37）
>
> **角色**：卷 2 核心机制 · 应用层组件专题章
>
> **强依赖**：卷 1 §10 应用启动与首帧 · 卷 2 §12 Binder IPC · 卷 2 §13 进程管理（13.A Framework 进程）· 卷 2 §20 ART 运行时
>
> **不重复**：AMS/PMS/WMS 的 Framework 总览已在卷 2 §13.A / §20 涉及；本卷 22 章**只讲四大组件的内部机制与稳定性风险**。

## 章定位

Activity / Service / Broadcast / ContentProvider 是 Android **应用层的 4 个核心组件**——它们的**生命周期、跨进程通信、ANR 风险、内存治理**是稳定性架构师必须能 30 分钟内定位问题的最小能力集。

本卷 22 章**只讲"四大组件"**这一主题，4 个子章各 9-10 篇，**总 36 篇正文**：

> **不在本卷 22 章的范围**：
> - **AMS / PMS / WMS 的 Framework 总览** → 卷 2 §13.A / 卷 1 §10
> - **进程模型**（zygote fork / OomAdjuster）→ 卷 2 §13.A
> - **Binder 驱动** → 卷 2 §12
> - **ART 运行时**（JIT / AOT / GC）→ 卷 2 §20
> - **Window / Surface / 渲染** → 卷 2 §19

## 子章导航

### 22.A · Activity（9 篇 · UI 生命周期）
**视角**：占线上 ANR 比例最高的组件（启动 + 跳转 + Input 焦点切换 + 内存治理）

- 01 Activity 全景
- 02 启动流程源码深潜 · launcher → AMS → ActivityThread
- 03 生命周期 · onCreate → onDestroy 全链路
- 04 启动模式与 Task 管理
- 05 Intent 与组件匹配
- 06 ConfigurationChange 与 Activity 重建
- 07 启动 ANR 全景
- 08 跳转卡顿与黑白屏
- 09 Activity 内存治理

### 22.B · Service（10 篇 · 后台组件）
**视角**：前台服务类型化 / 后台执行限制 / 多客户端管理 / WorkManager 演进

- 01 Service 全景
- 02 StartService 路径
- 03 BindService 路径
- 04 前台服务类型化限制
- 05 WorkManager 演进
- 06 多客户端与 Death 机制
- 07 Service ANR 全景
- 08 Service 进程保活与 TrimMemory
- 09 Binder 数量上限与 Service 数量上限

### 22.C · Broadcast（10 篇 · 跨进程事件）
**视角**：注册 / 发送 / 有序 / 粘性 / 后台限制 / 系统启动

- 01 Broadcast 全景
- 02 注册
- 03 发送
- 04 有序广播
- 05 粘性广播演进
- 06 LocalBroadcast 替代
- 07 后台限制
- 08 Broadcast ANR 全景
- 09 系统启动

### 22.D · ContentProvider（10 篇 · 数据访问）
**视角**：初始化 / CRUD / 跨进程 / Observer / Package Visibility / Binder ANR

- 01 ContentProvider 全景
- 02 初始化
- 03 CRUD
- 04 跨进程访问
- 05 Observer
- 06 Package Visibility
- 07 Binder ANR
- 08 案例
- 09 优化与监控

## 整体结构图

\\\
                ┌────────────────────────────┐
                │  22 · Android 四大组件     │
                │  36 篇正文 + 4 子章        │
                └────────────┬───────────────┘
                             │
       ┌─────────┬────────────┼────────────┬─────────┐
       │         │            │            │         │
   ┌───▼───┐ ┌───▼───┐  ┌─────▼────┐  ┌────▼────┐
   │22.A   │ │22.B   │  │  22.C     │  │  22.D   │
   │Activity│ │Service│  │ Broadcast │  │  CP     │
   │  9 篇  │ │ 9 篇  │  │  9 篇     │  │  9 篇   │
   │  UI    │ │后台   │  │ 跨进程事件 │  │ 数据访问 │
   └───────┘ └───────┘  └───────────┘  └─────────┘
\\\

## 阅读建议

### 30 分钟快速通道
1. 22.A-01 Activity 全景（建立 UI 组件模型）
2. 22.A-07 启动 ANR 全景（最高频的稳定性风险）
3. 22.B-01 Service 全景（建立后台组件模型）

### 系统学习顺序
`
22.A Activity 全套 9 篇
   ↓
22.B Service 全套 9 篇（与 22.A 协作：Activity 启动 Service）
   ↓
22.C Broadcast 全套 9 篇（与 22.A 协作：Activity 收广播）
   ↓
22.D ContentProvider 全套 9 篇（与其他三个组件都协作：Activity / Service / Broadcast 都可作为 CP 客户端）
`

## 工程基线

| 项 | 值 |
|---|---|
| AOSP | ndroid-17.0.0_r1（API 37） |
| 关键源码路径 | rameworks/base/services/core/java/com/android/server/am/ActivityManagerService.java<br>rameworks/base/services/core/java/com/android/server/wm/ActivityTaskManagerService.java<br>rameworks/base/services/core/java/com/android/server/am/ActiveServices.java<br>rameworks/base/core/java/android/app/Activity.java / ActivityThread.java / Instrumentation.java |
| 关键阈值常量 | \ACTIVITY_STARTING_STATE_CHANGE_TIMEOUT\ = 5s · \SERVICE_TIMEOUT\ = 20s · \BROADCAST_FG_TIMEOUT\ = 10s · \CONTENT_PROVIDER_PUBLISH_TIMEOUT\ = 10s |

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 22.A | 卷 2 §13.A | 13.A-04 应用进程首生 | zygote fork → ActivityThread |
| 22.A | 卷 2 §13.A | 13.A-02 AMS 冷启动 | AMS 启动判定 |
| 22.A | 卷 2 §20 | 20 ART 运行时 | Activity 内存治理 → ART 堆 |
| 22.B | 卷 2 §12 | 12 Binder | Service onBind 是 Binder 跨进程 |
| 22.C | 卷 2 §12 | 12 Binder | Broadcast 发送是 Binder 跨进程 |
| 22.D | 卷 2 §12 | 12 Binder | ContentProvider CRUD 是 Binder 跨进程 |

---

**返回**：[卷 2 核心机制](../index.md) · [章导航](./index.md)
