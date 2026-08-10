# 14 · 线程与 Handler 消息机制

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` LTS
>
> **角色**：卷 2 核心机制 · 线程与消息专题章
>
> **强依赖**：卷 1 §04 Linux Kernel 基础 · 卷 2 §13 进程管理 · 卷 2 §22 四大组件
>
> **不重复**：进程管理（task_struct/sched/cgroup）→ 卷 2 §13；四大组件 → 卷 2 §22；本卷 14 章**只讲 Handler 消息机制、epoll 事件循环、OEM Hook 三个专题**。

## 章定位

线程是 Android 应用的"骨架"，Handler 是"骨架上的经脉"，epoll 是"经脉的搏动"，OEM Hook 是"系统对骨架的二次改造"。

本卷 14 章**只讲这 3 个主题**：

> **不在本卷 14 章的范围**：
> - **进程 / 调度 / cgroup** → 卷 2 §13
> - **四大组件**（Activity/Service/BC/CP）→ 卷 2 §22
> - **Binder 跨进程** → 卷 2 §12
> - **网络 epoll 用法**（业务侧）→ 卷 2 §17

## 子章导航

### 14.A · Handler 消息机制（12 篇 · 核心）
**视角**：Android 主线程消息循环 + Looper / MessageQueue / Message 全栈 + 稳定性风险与诊断

子章内文件用 `A01-...A12-...` 编号空间。

### 14.B · OEM Hook 全景（16 篇 · 专题）
**视角**：5 大层（Kernel / HAL / ART / Framework / App）+ 5 大场景（隐私 / 后台 / 双开 / 游戏 / 折叠屏）+ 5 大 OEM 风格对比

子章内文件用 `B01-...B16-...` 编号空间。

### 14.C · epoll 与事件循环（2 篇 · 基础）
**视角**：Linux epoll 内核实现 + Android 主线程消息循环的 epoll 用法

子章内文件用 `C01-...C02-...` 编号空间。

## 整体结构图

```
                ┌────────────────────────────┐
                │  14 · 线程与 Handler       │
                │  30 篇正文 + 3 子章        │
                └────────────┬───────────────┘
                             │
       ┌────────────┬────────┴────────┬────────────┐
       │            │                 │            │
   ┌───▼────┐  ┌────▼─────┐    ┌─────▼─────┐
   │ 14.A   │  │  14.B    │    │   14.C    │
   │Handler │  │OEM Hook  │    │  epoll   │
   │ 12 篇  │  │  16 篇   │    │  2 篇    │
   │ 核心   │  │  专题   │    │  基础   │
   └────────┘  └──────────┘    └──────────┘
```

## 阅读建议

### 30 分钟快速通道
1. 14.A · Handler 消息机制总览（Android 主线程消息循环模型）
2. 14.C · epoll 总览（事件循环底层）
3. 14.B · OEM Hook 全景图（OEM 二次改造的整体地图）

### 系统学习顺序
```
14.C epoll（基础）→ 14.A Handler（核心）→ 14.B OEM Hook（专题）
```

## 工程基线

| 项 | 值 |
|---|---|
| AOSP | `android-17.0.0_r1`（API 37） |
| 关键源码路径 | `frameworks/base/core/java/android/os/Handler.java`<br>`frameworks/base/core/java/android/os/Looper.java`<br>`frameworks/base/core/java/android/os/MessageQueue.java` |
| 关键工具 | `LooperPrinter` / `Choreographer` / `StrictMode` |

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 14.A Handler | 卷 2 §13.A | 13.A-02 AMS 冷启动 | Handler 是冷启动主线程消息循环 |
| 14.A Handler | 卷 2 §22.A | 22.A-03 生命周期 | Activity onCreate 等回调经 Handler |
| 14.B OEM Hook | 卷 2 §13.A | 13.A-02 AMS 冷启动 | Framework 层 Hook AMS/WMS/PMS |
| 14.B OEM Hook | 卷 2 §15 | 15 内存管理 | Hook 涉及 Native 堆/ART 堆 |
| 14.C epoll | 卷 2 §17 | 17 Socket | 网络 epoll 业务用法 |

---

**返回**：[卷 2 核心机制](../index.md) · [章导航](./index.md)
