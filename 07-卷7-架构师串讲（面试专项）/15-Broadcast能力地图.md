---
title: Broadcast 能力地图
hide:
  - toc
---

# Broadcast 能力地图 v2 · 架构师视角（AOSP 17）

**v2 升级（2026-08-12）**：从 v1 8 项能力扩展为 6 篇深挖 / 12+ 实战案例 / AOSP 17 新特性（RECEIVER_EXPORTED 强制 / MessageQueue 无锁 / 分代 GC）/ 4 工具 + 3 目标治理框架。

> 系列深度重写：[卷 2 · 22.C · Broadcast 7 篇深挖](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/00-Broadcast系列导读.md)
> 配套实战附录：[B07 · 真实案例附录 + 12 案例分级 + 12 命令集](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B07_Broadcast_Real_Cases.md)

**高密度单页**：6 篇能力总表 + 跨篇消费矩阵 + AOSP 17 速查 + 12 案例分级 + 4 工具稳定性速查。

[全屏打开 v2](broadcast-capability-map-v2.html){ target=_blank } · [v1 旧版](broadcast-capability-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../broadcast-capability-map-v2.html" title="Broadcast 能力地图 v2" loading="lazy"></iframe>
</div>

互通：[AMS](ams-components-map.html) · [Activity](activity-capability-map.html) · [Service](service-capability-map.html) · [Provider](provider-capability-map.html)

---

## v2 主要升级（vs v1）

| 维度 | v1 | v2 |
|------|-----|-----|
| 能力数 | 8 项 | 6 篇（按 6 篇深挖重组） |
| 案例 | 无 | 12+ 实战案例（4 级分类） |
| AOSP 17 速查 | 无 | 7 项新特性 |
| 治理框架 | 无 | 4 工具 + 3 目标 |
| 真实 perfetto 数据 | 无 | 整合 E12（22.4s phone ANR） |
| 配套深挖 | 无 | B01-B07 7 篇系列（~242k 字符） |

## 系列配套

| 篇 | 主题 | 字符 |
|---|------|------|
| [B01](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B01_Broadcast_Overview.md) | 全景：四角色/五状态/六阶段 | 42k |
| [B02](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B02_Broadcast_Send.md) | 发送路径源码走读 | 36k |
| [B03](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B03_Broadcast_Scheduler.md) | 调度与队列（FG/BG/Offload） | 29k |
| [B04](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B04_Broadcast_Receive.md) | 接收路径源码走读 | 31k |
| [B05](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B05_Broadcast_Variants.md) | 进阶变体（Sticky/Ordered/Local/System） | 28k |
| [B06](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B06_Broadcast_ANR_Governance.md) | ANR 治理 | 29k |
| [B07](../02-卷2-核心机制/22-Android四大组件/22.C-Broadcast/B07_Broadcast_Real_Cases.md) | 真实案例附录（新增） | 25k |
