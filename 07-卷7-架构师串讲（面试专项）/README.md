# 卷 7 架构师串讲（面试专项）

> **卷定位**：把 Process / Memory / IO 三个核心模块从上层到下层串成一条诊断线，以真实业务场景驱动，给 Android 稳定性架构师做面试准备。
> **基线**：AOSP 17（API 37，CinnamonBun）+ Kernel `android17-6.18` GKI
> **工程坐标**：`Android_Stability/07-Interview-Series/`

## 三篇串讲

每篇以一个真实业务症状为主线，从进程 / 内存 / IO 三个视角同时给出归因路径——不写"进程为主、其他陪衬"的单模块文章。

| # | 标题 | 真实场景 / 视角 | 进程视角 | 内存视角 | IO 视角 |
|---|------|---------|---------|---------|---------|
| [01](01-冷启动慢的全栈归因.md) | 冷启动慢的全栈归因：从 fork 到第一帧的 3 维诊断 | App 冷启动 800ms → 3.2s | AMS 决策 / Zygote fork / adj 写入 | ART GC / Native 堆 / mmap 资源 | so 加载 / dex 优化 / 资源读 |
| 02 | Native 内存泄漏的跨维度排查 | App Native 内存持续增长触发 LMKD | 谁持有 / LMKD 杀 / cgroup memory.max | scudo Quarantine / 软引用 / Bitmap | mmap 文件不释放 / page cache |
| 03 | 后台 IO 卡顿：cgroup io.weight 调度真相 | App 切后台主线程 IO 阻塞 | adj 切换 / cgroup 节点迁移 | page cache / dirty page / writeback | cgroup io.max / io.weight / bfq |
| [04](04-应用冷启动全景：从按键到首帧的架构地图.md) | 应用冷启动全景：从按键到首帧的架构地图 | **组件地图型**（6 层子系统切片，与 01 互补） | Zygote fork / ProcessRecord / adj 切换 | dex2oat / 分代 GC / OOMAdj | binder 初始化 / ContentProvider 提前初始化 |
| [05](05-系统冷开机全景：从电源键到桌面的可观测性地图.md) | 系统冷开机全景：从电源键到桌面的可观测性地图 | **可观测性地图型**（6 大段 × 7 工具矩阵，与 04 镜像） | init / zygote / system_server / launcher | PMS 扫描 / ART 预加载 | 串口 / dmesg / logcat / systrace / bootstat |
| [06](06-应用冷启动优化：4阶段闭环+8手段+5业内实践.md) | 应用冷启动优化：4 阶段闭环 + 8 手段 + 5 业内实践 | **优化方法论型**（与 04 镜像，方法论骨架 + 真实案例） | Application 异步化 / ContentProvider 推迟 | 视图懒加载 / 首帧 4 vsync | 微信 35% / 抖音 50% / 阿里 27% |
| [07](07-系统冷开机优化：5段诊断+10手段+5业内实践.md) | 系统冷开机优化：5 段诊断 + 10 手段 + 5 业内实践 | **优化方法论型**（与 05 镜像，按段分述） | 内核裁剪 / init.rc 精简 / Zygote preload | PMS 扫描优化 / Cloud Profile / 服务并行化 | Pixel 9 年 70% / MIUI 14 28% / 4GB 节省 25s |

> **04-07 完整闭环（启动专项 4 篇就位）**：
> - 04 = 应用冷启动组件地图（长什么样）
> - 05 = 系统冷开机可观测性地图（用什么工具看）
> - 06 = 应用冷启动优化方法论（怎么改 + 怎么验证）
> - 07 = 系统冷开机优化方法论（5 段诊断 + 10 手段）
> - 面试时被问"启动慢怎么定位"，用 05 矩阵；问"完整链路长什么样"，用 04 地图；问"应用冷启动怎么优化"，用 06；问"系统冷开机怎么优化"，用 07

## 串联关系

```
[01]  冷启动慢
       ↓ fork 后第一帧绘制
       ↓ ART GC + 资源读 触发 Native 堆增长
[02]  Native 内存泄漏（[01] 的下游症状）
       ↓ cgroup memory.max 持续被打到
       ↓ LMKD 开始杀，但杀的策略不均
[03]  IO 卡顿（[01] [02] 的另一个下游）
       ↓ cgroup 节点迁移 + io.weight 切换
       ↓ 主线程 IO 阻塞，间接触发冷启动回退
[04]  应用冷启动全景（与 01 互补，组件地图型）
       ↓ 给 01 提供"从哪条边界切入"的入口
       ↓ 给面试提供"6 层子系统 × 60+ 关键方法"的全局视角
[05]  系统冷开机全景（与 04 镜像，可观测性地图型）
       ↓ 给 04 提供"启动前段（boot_completed 之前）"的可观测性入口
       ↓ 给面试提供"6 大段 × 7 工具"的可观测性矩阵
[06]  应用冷启动优化（与 04 镜像，优化方法论型）
       ↓ 给 04 提供"5 耗时点 + 8 优化手段"的可执行方法
[07]  系统冷开机优化（与 05 镜像，优化方法论型）
       ↓ 给 05 提供"5 段诊断 + 10 优化手段"的可执行方法
```

## 面试宏观 HTML 地图

浏览器直接打开（不依赖 mkdocs），或走站内 Markdown 壳页（iframe）：

| 文件 | 面试用途 |
|------|---------|
| [binder-architecture-map.html](binder-architecture-map.html) | 静态全屏 HTML；站内嵌入见 [08-Binder分层架构图](08-Binder分层架构图.md) |
| [cgroup-oomadj-cpu-io-map.html](cgroup-oomadj-cpu-io-map.html) | 静态全屏 HTML；站内嵌入见 [09-cgroup-oomadj-CPU-IO调度组串联图](09-cgroup-oomadj-CPU-IO调度组串联图.md) |
| [io-architecture-map.html](io-architecture-map.html) | 静态全屏 HTML；站内嵌入见 [10-IO分层架构图](10-IO分层架构图.md) |
| [memory-architecture-map.html](memory-architecture-map.html) | **蓝图检视**；站内嵌入见 [11-内存分层架构图](11-内存分层架构图.md) |
| [ams-components-map.html](ams-components-map.html) | **AMS 能力地图**；站内见 [12](12-AMS四大组件架构图.md) |
| [wms-components-map.html](wms-components-map.html) | **WMS 能力地图**；站内见 [18](18-WMS能力地图.md) |
| [input-components-map.html](input-components-map.html) | **Input 能力地图**；站内见 [19](19-Input能力地图.md) |
| [ams-wms-input-architecture-map.html](ams-wms-input-architecture-map.html) | **AMS×WMS×Input 分层**；站内见 [17](17-AMS×WMS×Input分层架构图.md) |
| [activity-capability-map.html](activity-capability-map.html) | **Activity**；站内见 [13](13-Activity能力地图.md) |
| [service-capability-map.html](service-capability-map.html) | **Service**；站内见 [14](14-Service能力地图.md) |
| [broadcast-capability-map-v2.html](broadcast-capability-map-v2.html) | **Broadcast v2**；站内见 [15](15-Broadcast能力地图.md) |
| [provider-capability-map.html](provider-capability-map.html) | **ContentProvider**；站内见 [16](16-ContentProvider能力地图.md) |
| [ai-agent-architecture-map.html](ai-agent-architecture-map.html) | **AI Agent 能力地图**；站内见 [20](20-AI-Agent能力地图.md) |

> **约定**：本卷（及任意公开卷）同目录新增 `*.html` 交互图后，`prepare_web_docs` 会自动生成 `map-<stem>.md` 壳页并进导航；若已有手写壳页（如 08–20）则不再重复。

> **视觉分代**：08–10 旧式叠层；11 内存蓝图；**12–16 / 18–20 能力地图**；17 为 AMS×WMS×Input 分层串联；20 为跨域 AI Agent。

> Binder 机制正文仍在卷 2 第 12 章；本图只做「开口第一张图」，避免面试时从细节堆里找入口。

## 阅读路径

- **面试准备**：先刷 HTML 地图（Binder / cgroup / IO / 内存），再按 04 → 05 → 01 → 02 → 03 读文；04/05 建组件与可观测性，01-03 按症状深挖
- **现场排查**：直接定位到对应篇，按"症状归因表"对号入座
- **架构演进**：第 3 篇末尾"心法 3 条"覆盖 3 篇通用思考框架
- **配套图示**：[cgroup × oom_adj × CPU × IO 调度组串联图](cgroup-oomadj-cpu-io-map.html)（独立 HTML，Pages 可直开）

## 不重复内容

本卷不重复展开：
- 进程诞生细节 → 13.A-03 / 13.A-04
- 内存模型细节 → 15.A-A12 / 15.B-B05
- cgroup 节点细节 → 15.A-A08 / 15.B-B10
- IO 调度细节 → 16.A / 16.B

本卷只做"集成视角的导航 + 3 维交叉诊断"。

## 工程基线

| 参数 | 默认值 | 选用准则 | 踩坑提醒 |
|------|-------|---------|---------|
| 冷启动基线 | top-app 800-1200ms | 1.5s 内为合格 | >2s 必查 ART GC + so 加载 |
| Native 内存 | 占进程总内存 30-50% | 单 so > 80MB 必有优化空间 | 5+ so 加载要警惕 IO 反压 |
| cgroup memory.max | top-app 4GB / background 512MB | top-app 不限反而是 bug | background < 256MB 启动会被节流 |
| cgroup io.weight | top-app 500 / background 100 | 磁盘型 App 可调 800 | io.weight 不影响前台 UI 线程 |
