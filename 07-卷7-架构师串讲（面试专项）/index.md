# 卷 7　架构师串讲（面试专项）

> **本卷定位**：以真实业务症状为主线，把 Process / Memory / IO 从上层到下层串成一条诊断线，服务 Android 稳定性架构师面试准备。
> **基线**：AOSP 17 + Kernel android17-6.18 GKI
> **不重复**：进程/内存/IO/Binder 细节机制见卷 2 对应章；本卷只做三维交叉导航 + 面试宏观地图。

| 篇 | 标题 | 视角 |
|---|------|------|
| 01 | [冷启动慢的全栈归因](01-冷启动慢的全栈归因.md) | 问题归因型 · 3 维诊断 |
| 02 | [Native 内存泄漏的跨维度排查](02-Native内存泄漏的跨维度排查.md) | 问题归因型 · 3 维诊断 |
| 03 | [后台 IO 卡顿：cgroup io.weight 调度真相](03-后台IO卡顿-cgroup-io-weight调度真相.md) | 问题归因型 · 3 维诊断 |
| 04 | [应用冷启动全景：从按键到首帧的架构地图](04-应用冷启动全景：从按键到首帧的架构地图.md) | 组件地图型 · 6 层子系统切片 |
| 05 | [系统冷开机全景：从电源键到桌面的可观测性地图](05-系统冷开机全景：从电源键到桌面的可观测性地图.md) | 可观测性地图型 · 6 大段 × 7 工具矩阵 |
| 06 | [应用冷启动优化：4 阶段闭环 + 8 手段 + 5 业内实践](06-应用冷启动优化：4阶段闭环+8手段+5业内实践.md) | 优化方法论型 · 与 04 镜像 |
| 07 | [系统冷开机优化：5 段诊断 + 10 手段 + 5 业内实践](07-系统冷开机优化：5段诊断+10手段+5业内实践.md) | 优化方法论型 · 与 05 镜像 |
| 08 | [Binder 分层架构图](08-Binder分层架构图.md) | 交互图 · Client\|Server 类名/`struct`（站内 iframe） |
| 09 | [cgroup × oom_adj 调度组串联图](09-cgroup-oomadj-CPU-IO调度组串联图.md) | 交互图 · OomAdj 扇出 CPU/IO |
| 10 | [IO 分层架构图](10-IO分层架构图.md) | 交互图 · App→VFS→PageCache→Block→UFS 类/`struct` |

### 面试宏观 HTML 地图

| 地图 | 用途 |
|------|------|
| [Binder 架构地图](binder-architecture-map.html) | 分层 Client\|Server 架构图（类名 / `struct` 对照，对齐卷2·12）——站内页见 [08](08-Binder分层架构图.md) |
| [cgroup × oom_adj × CPU × IO](cgroup-oomadj-cpu-io-map.html) | OomAdj 扇出调度组串联——站内页见 [09](09-cgroup-oomadj-CPU-IO调度组串联图.md) |
| [IO 架构地图](io-architecture-map.html) | IO 全链路分层（类名 / `struct`，对齐卷2·16）——站内页见 [10](10-IO分层架构图.md) |

更完整的导读见 [README](README.md)。
