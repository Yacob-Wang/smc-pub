# 15 · 内存管理全链路

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` LTS
>
> **角色**：卷 2 核心机制 · 内存专题章
>
> **强依赖**：卷 1 §04 Linux Kernel 基础 · 卷 2 §13 进程管理（13.A Framework / 13.B Kernel）· 卷 2 §20 ART 运行时（GC）
>
> **不重复**：进程 / 调度 / cgroup → 卷 2 §13；ART 内部 GC 详细算法 → 卷 2 §20.C；四大组件内存治理 → 卷 2 §22.A.09；本卷 15 章**只讲"内存管理全链路"——从 Android 视角的内存分类、Framework 视角的 onTrimMemory/ProcessRecord、Kernal 视角的 mmap/VMA/reclaim、到 LMKD 杀进程**。

## 章定位

内存是 Android 稳定性的**头号杀手**——OOM / 内存泄漏 / 杀进程 / 卡顿 / 冷启动慢 5 大类问题，根因 80% 落在内存子系统的某一环。

本卷 15 章**只讲"内存管理"**这一主题，3 个子章各 4-11 篇，**总 25 篇正文**：

## 子章导航

### 15.A · Kernel 与 Android 视角（10 篇 · 底层机制）
- A01 内存分类学：5 大管理职责
- A02 byte 的双重视角：加载与运行
- A03 ART 堆与 GC 的设计动机
- A04 Native 堆与分配器：bionic/scudo
- A05 进程虚拟地址子系统：mmap / VMA / 缺页
- A06 物理内存组织与伙伴系统：Node / Zone / Page
- A07 内存回收子系统：LRU / MGLRU / kswapd
- A08 分配与回收的设计权衡
- A09 20 年演进史：从内核 LMK 到 MemoryLimiter
- A10 未来方向：基于真实信息的 6 大演进路径

### 15.B · Framework 视角（11 篇 · FWK 内存账本）
- B01 FWK 内存管理全景：onTrimMemory 5 大机制
- B02 ComponentCallbacks2 / onTrimMemory 7 等级
- B03 AMS 内存决策链：何时调 trimMemory
- B04 onTrimMemory 派发机制：ProcessList → Application → Activity
- B05 ProcessRecord 内存账本深入
- B06 dumpsys meminfo 解读：从输出反推 FWK 账本
- B07 内存压力检测：Kernel PSI / memcg → AMS / App
- B08 跨层协作：一次 trimMemory 派发的 5 层剧本
- B09 Framework 层内存账本：ProcessRecord 5 维 14 字段
- B10 一次 page-fault 的 5 层协作
- B11 保护与释放的协同：adj 体系与 4 大释放源

### 15.C · 实战与治理（4 篇 · 应用 + 杀进程）
- C01 App 侧资源释放最佳实践
- C02 杀进程决策子系统：LMKD / MemoryLimiter
- C03 杀进程时序：trimMemory-80 → lmkd kill
- C04 收口 + 治理：FWK 视角的 10 大内存问题与监控

## 整体结构图

```
                ┌────────────────────────────┐
                │  15 · 内存管理全链路        │
                │  25 篇正文 + 3 子章        │
                └────────────┬───────────────┘
                             │
       ┌────────────┬────────┼────────┬────────────┐
       │            │        │        │            │
   ┌───▼────┐  ┌────▼────┐ ┌▼──────┐ ┌▼────────┐
   │ 15.A   │  │  15.B   │ │ 15.C  │ │ 跨章引用  │
   │Kernel  │  │   FWK   │ │ 实战   │ │  →§13/§20 │
   │  10 篇 │  │  11 篇  │ │ 4 篇  │ │          │
   └────────┘  └─────────┘ └───────┘ └──────────┘
```

## 工程基线

| 项 | 值 |
|---|---|
| AOSP | `android-17.0.0_r1`（API 37） |
| 关键阈值 | `TRIM_MEMORY_RUNNING_MODERATE` = 60 · `TRIM_MEMORY_COMPLETE` = 80 · LMK oom_score_adj 阈值（cached/empty/visible/perceptible）|

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 15.A | 卷 2 §13.B | 13.B Kernel 进程 | OOM 与 cgroup memory 子系统 |
| 15.B | 卷 2 §13.A | 13.A Framework 进程 | onTrimMemory 由 AMS 派发 |
| 15.C | 卷 2 §13.C | 13.C 杀进程专题 | LMKD 杀进程链路 |
| 15.C | 卷 2 §20 | 20 ART 运行时 | ART 堆与 GC 内部机制 |

---

**返回**：[卷 2 核心机制](../index.md)
