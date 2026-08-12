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
| 11 | [内存分层架构图](11-内存分层架构图.md) | 蓝图检视 · 四账本会合 / 释放阀 |
| 12 | [AMS 能力地图](12-AMS四大组件架构图.md) | 控制平面 · AMS 能力目录 / 消费矩阵 / 稳定性 |
| 13 | [Activity 能力地图](13-Activity能力地图.md) | 同款 · UI 前台门面 |
| 14 | [Service 能力地图](14-Service能力地图.md) | 同款 · 后台执行面 |
| 15 | [Broadcast 能力地图](15-Broadcast能力地图.md) | 同款 · 事件分发面 |
| 16 | [ContentProvider 能力地图](16-ContentProvider能力地图.md) | 同款 · 跨进程数据面 |
| 17 | [AMS × WMS × Input 分层架构图](17-AMS×WMS×Input分层架构图.md) | 交互图 · App/Fwk/Native/Kernel 四层 × AMS/WMS/IMS 三线（类/`struct` 串联 + 三场景流） |
| 18 | [WMS 能力地图 · 架构师视角](18-WMS能力地图.md) | **能力地图**：显示控制平面（12 项窗口能力 / 5 大架构责任 / 决策树 / 不可替代性） |
| 19 | [Input 能力地图 · 架构师视角](19-Input能力地图.md) | **能力地图**：输入控制平面（12 项输入能力 / 5 大架构责任 / 决策树 / 不可替代性） |
| 20 | [AI Agent 能力地图 · 架构师视角](20-AI-Agent能力地图.md) | **能力地图**：跨域专题（12 项 AI Agent 能力 / 5 大架构责任 + 7 大 Android 稳定性落地） |

### 面试宏观 HTML 地图

| 地图 | 用途 |
|------|------|
| [Binder 架构地图](binder-architecture-map.html) | 分层 Client\|Server 架构图（类名 / `struct` 对照，对齐卷2·12）——站内页见 [08](08-Binder分层架构图.md) |
| [cgroup × oom_adj × CPU × IO](cgroup-oomadj-cpu-io-map.html) | OomAdj 扇出调度组串联——站内页见 [09](09-cgroup-oomadj-CPU-IO调度组串联图.md) |
| [IO 架构地图](io-architecture-map.html) | IO 全链路分层（类名 / `struct`，对齐卷2·16）——站内页见 [10](10-IO分层架构图.md) |
| [内存架构地图](memory-architecture-map.html) | **蓝图检视**：四账本会合 + 释放阀（对齐卷2·15）——站内页见 [11](11-内存分层架构图.md) |
| [AMS 能力地图](ams-components-map.html) | **能力地图**：控制平面（对齐 9.3/13/15/22）——站内页见 [12](12-AMS四大组件架构图.md) |
| [WMS 能力地图](wms-components-map.html) | **能力地图**：显示控制平面（12 项 / 5 大责任 / 决策树）——站内页见 [18](18-WMS能力地图.md) |
| [Input 能力地图](input-components-map.html) | **能力地图**：输入控制平面（12 项 / 5 大责任 / 决策树）——站内页见 [19](19-Input能力地图.md) |
| [AI Agent 能力地图](ai-agent-architecture-map.html) | **能力地图**：跨域专题（LLM 驱动 + 5 大责任 + 7 大 Android 稳定性场景）——站内页见 [20](20-AI-Agent能力地图.md) |
| [Activity 能力地图](activity-capability-map.html) | **能力地图**：UI 前台门面——站内页见 [13](13-Activity能力地图.md) |
| [Service 能力地图](service-capability-map.html) | **能力地图**：后台执行面——站内页见 [14](14-Service能力地图.md) |
| [Broadcast 能力地图](broadcast-capability-map-v2.html) | **能力地图**：事件分发面——站内页见 [15](15-Broadcast能力地图.md) |
| [Provider 能力地图](provider-capability-map.html) | **能力地图**：跨进程数据面——站内页见 [16](16-ContentProvider能力地图.md) |
| [AMS × WMS × Input 分层架构图](ams-wms-input-architecture-map.html) | **三方串联**：App/Fwk/Native × 三线，含冷启动/触摸/ANR 三场景符号链——站内页见 [17](17-AMS×WMS×Input分层架构图.md) |

更完整的导读见 [README](README.md)。
