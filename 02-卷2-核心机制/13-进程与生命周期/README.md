# 13 · 进程管理

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` LTS
>
> **角色**：卷 2 核心机制 · 进程子系统专题章
>
> **强依赖**：卷 1 §04 Linux Kernel 基础 · 卷 1 §08 Zygote 与 ART 启动 · 卷 1 §10 应用启动与首帧
>
> **不重复**：task_struct/fork/execve/signal 等 Kernel 视角的纯机制已在卷 1 §04 展开；本卷 13.B 视角是"作为 Android 进程子系统的可观测与稳定性入口"。

## 章定位

进程是 Android 栈**最复杂、跨层最深、咬人最广**的子系统。**30%+ 的线上 P0 故障**（ANR / OOM / 卡死 / LMKD 杀进程 / 启动慢 / 黑屏）根因都落在本子系统。

本卷 13 章**只讲"进程管理"**这一主题——从 Framework 视角（应用进程如何被 AMS 调度、Zygote 如何 fork、ART 进程内世界）到 Kernel 视角（task_struct 落地、调度器、cgroup 约束、信号、IPC），再到两个**横切专题**（杀进程 + cgroup），最后给出**进程稳定性风险地图与诊断工具栈**收口。

> **不在本卷 13 章的范围**：
> - **Android 四大组件**（Activity / Service / Broadcast / ContentProvider）的机制 → 卷 2 §22
> - **程序加载与执行**（ELF / DEX / ClassLoader / 资源加载）→ 卷 2 §23
> - **Binder IPC 深度** → 卷 2 §12
> - **ART 运行时**（JIT / AOT / GC / Oat）→ 卷 2 §20
> - **线程模型**（Handler / 线程池 / 并发模式）→ 卷 2 §14
> - **内存管理**（含 ART 堆 / LMKD）→ 卷 2 §15
> - **IO 与存储**（含进程 IO 行为）→ 卷 2 §16

## 子章导航

### 13.A · Framework 进程与生命周期（8 篇 · 总览+实战）
**视角**：Framework 层（AMS / Zygote / ActivityThread / ART 进程内世界）

| 角色 | 标题 | 关联 |
|---|---|---|
| 总览 | 进程总览：从点图标看 app 进程的诞生消亡与全栈抽象 | 整章地图 |
| 启动链路 | AMS 冷启动判定与进程启动链路 | 冷启动 |
| 孵化器 | Zygote · Android 进程工厂 | 进程模型 |
| 进程内 | 应用进程首生 · fork 到 ActivityThread | 跨层 |
| 运行时 | ART 进程内世界 · JIT / AOT / GC | 卷 2 §20 |
| 接口 | Framework 视角的 Kernel 进程接口 · procfs / cgroup / pidfd | Kernel 接口 |
| 调度风险 | 调度与资源 · CFS 与进程生死 | 调度器 |
| 风险地图 | 进程稳定性风险全景与跨层治理 | 章收口 |

### 13.B · Kernel 进程子系统（13 篇 · 完整主线）
**视角**：Linux Kernel 5.10 / 6.18（Android 12-17 主流内核）

主线：`结构（task_struct）→ 行为（fork/exec/exit）→ 调度（CFS/RT/DL/SMP）→ 控制（cgroup/信号）→ 协作（IPC）→ 调试（ftrace/perfetto）`

| 阶段 | 标题 |
|---|---|
| A 总览 | 进程子系统全景与边界契约 / task_struct 全景拆解 |
| B 生命周期 | 进程的诞生（fork/clone/vfork）→ 进程的执行（execve）→ 进程的退出（do_exit） |
| C 调度 | 调度基础架构 → CFS 调度器 → RT/Deadline/Idle → 多核 SMP + EAS |
| D 控制 | cgroup v2 内核实现 → 信号机制 → 进程间通信 |
| E 调试 | 进程调试与稳定性关联（ftrace / perfetto / PSI / 3 实战案例） |

### 13.C · 杀进程专题（5 篇 · 横切实战）
**视角**：杀进程是线上 P0 高发场景，本专题从 AMS 决策到进程完全退出全链路拆解

- 杀进程全链路：从 AMS 触发到进程完全退出
- do_exit 内部 9 个 sub-step 深潜
- 杀进程慢的真正根因：诱因 · 根因 · 证伪
- 杀进程监控与治理：ftrace / perfetto / 告警 / 治理
- 杀进程慢的根因定位实战（Framework 视角收口）

### 13.D · cgroup 横切专题（6 篇 · 横切核心）
**视角**：cgroup 自身作为主模块的解读（区别于其他章"cgroup 是子模块"的视角）

- cgroup 的诞生与历史演进 · 从 2006 到 Android 17
- cgroup 核心抽象 · subsys / css / cftype / cgroup_file
- cgroup 三大资源维度的统一抽象 · Process / Memory / IO
- Android 17 cgroup 树与 libprocessgroup
- cgroup 与稳定性的核心关系 · OOM / Throttle / 杀进程
- cgroup 可观测性全景与风险地图 · 实战收口

## 整体结构图

```
                 ┌────────────────────────────┐
                 │  13 · 进程管理             │
                 │  32 篇正文 + 4 子章        │
                 └────────────┬───────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
   ┌────▼────┐         ┌──────▼──────┐         ┌────▼────┐
   │ 13.A   │         │  13.B       │         │ 13.C   │
   │Framework│         │  Kernel    │         │ 杀进程  │
   │  8 篇  │         │  13 篇      │         │  5 篇  │
   │ AMS/   │         │ task_struct│         │  横切   │
   │Zygote/ │         │ fork/exec/ │         │  实战   │
   │  ART   │         │ CFS/cgroup │         │         │
   └────┬────┘         └──────┬──────┘         └────┬────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                       ┌──────▼──────┐
                       │   13.D      │
                       │  cgroup     │
                       │   6 篇      │
                       │  横切核心   │
                       └─────────────┘
```

## 阅读建议

### 30 分钟快速通道
1. 13.A · 进程总览（建立协作模型）
2. 13.B · 进程子系统全景（拿到 Kernel 视角地图）
3. 13.C · 杀进程全链路（线上最高频的故障类型）

### 系统学习顺序
```
13.A 总览 → 13.A 启动链路 → 13.A 孵化器 → 13.A 进程内
   ↓
13.B 全景 → task_struct → fork → execve → do_exit
   ↓
13.B 调度基础 → CFS → RT/DL → 多核 SMP
   ↓
13.B cgroup v2 → 信号 → IPC
   ↓
13.C 杀进程全链路（横切，回到 13.A 调度风险做交叉验证）
   ↓
13.D cgroup 横切（从另一视角巩固 cgroup）
   ↓
13.B 调试 + 13.A 风险地图 + 13.C 杀进程实战 → 收口
```

## 工程基线

| 项 | 值 |
|---|---|
| AOSP | `android-17.0.0_r1`（API 37） |
| Linux Kernel | `android17-6.18` LTS |
| 历史参考 | 13.B Kernel 进程系列主基线为 AOSP 14 + android14-5.10/5.15，引用时保留 AOSP 14 标注，关键差异处单独说明 |
| 工具栈 | ftrace / perfetto / PSI / bpftrace / dumpsys / procrank / ps -T |

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 13.A | 卷 1 §04 | 4.A 系统调用 | 进程 fork/exec 必经路径 |
| 13.A | 卷 1 §08 | 08 Zygote 启动 | Zygote 进程模型基础 |
| 13.A | 卷 1 §10 | 10 应用启动 | 应用进程冷启动链路 |
| 13.A | 卷 2 §20 | 20 ART 运行时 | 进程内 JIT/AOT/GC |
| 13.A | 卷 2 §22 | 22 四大组件 | 进程与组件协作 |
| 13.B | 卷 1 §04 | 4.A 系统调用 | sys_clone / sys_execve / sys_kill |
| 13.C | 卷 2 §15 | 15 内存管理 | OOM / LMKD 杀进程触发条件 |
| 13.D | 卷 2 §15 | 15 内存管理 | memcg 视角 |
| 13.D | 卷 2 §16 | 16 IO 与存储 | blkio 视角 |

---

**返回**：[卷 2 核心机制](../index.md) · [章导航](./index.md)
