---
title: WMS 能力地图 · 架构师视角
hide:
  - toc
---

# WMS 能力地图 · 架构师视角

站在架构师视角：**WMS = Android 的「显示控制平面」**——system_server 内 12 项窗口与显示核心服务的总指挥，把"window 长什么样、谁在上、谁在用、谁能截屏、谁会卡"这 6 件事统一在一个进程里给答案。本页不只画能力目录，而是按架构师思维回答五问：

1. **WMS 在 Android 中的架构意义** —— 5 大架构责任（户口 / 调度 / 显示 / 治理 / 桥）+ single point of failure
2. **WMS 在 system_server 内的位置** —— 与 ATMS/IMS/SurfaceFlinger/AMS 的边界（同心圆模型）
3. **历史演进** —— 6 代演进（Froyo → Q-R 关键分水岭 → AOSP 17 多窗口生态）
4. **能力总表** —— 12 项能力（带「架构责任」列 + 架构师为什么保留）
5. **架构师决策树** —— 5 个「为什么这么设计」+ 7 大不可替代性论证

对齐：卷1·9.3 · 卷2·14 (WMS) · 17 (Input) · 22 · 卷3·27-D02 · E12。

与卷 7 同族互通：

- AMS 同款（架构师视角）：[AMS 能力地图](12-AMS四大组件架构图.md) · [AMS html](ams-components-map.html)
- AMS × WMS × Input 三方串联：[分层架构图](17-AMS×WMS×Input分层架构图.md)
- 四大组件能力地图（高密度单页表）：[Activity](activity-capability-map.html) · [Service](service-capability-map.html) · [Broadcast](broadcast-capability-map-v2.html) · [Provider](provider-capability-map.html)

[全屏打开交互图](wms-components-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../wms-components-map.html" title="WMS 能力地图 · 架构师视角" loading="lazy"></iframe>
</div>

静态资源：同目录 [`wms-components-map.html`](wms-components-map.html)。
