---
title: Input 能力地图 · 架构师视角
hide:
  - toc
---

# Input 能力地图 · 架构师视角

站在架构师视角：**Input = Android 的「输入控制平面」**——system_server 内 12 项输入事件核心服务的总指挥，把"触摸 / 按键 / sensor 来自哪里、如何分类、去哪个 App、App 不响应怎么办、延迟如何观测"这 6 件事统一在一个进程里给答案。本页不只画能力目录，而是按架构师思维回答五问：

1. **Input 在 Android 中的架构意义** —— 5 大架构责任（源头 / 读取 / 派发 / 接收 / 治理）+ single point of failure
2. **Input 在 system_server 内的位置** —— 与 WMS/AMS/SurfaceFlinger/Kernel 的边界（同心圆模型）
3. **历史演进** —— 6 代演进（Froyo → Q-R 关键分水岭 → AOSP 17 延迟观测）
4. **能力总表** —— 12 项能力（带「架构责任」列 + 架构师为什么保留）
5. **架构师决策树** —— 5 个「为什么这么设计」+ 7 大不可替代性论证

对齐：卷1·9.3 · 卷2·14 (WMS) · 17 (Input) · 22 · 卷3·27-D02 · E12。

与卷 7 三姐妹篇互通：

- AMS 同款（架构师视角）：[AMS 能力地图](12-AMS四大组件架构图.md) · [AMS html](ams-components-map.html)
- WMS 同款（架构师视角）：[WMS 能力地图](18-WMS能力地图.md) · [WMS html](wms-components-map.html)
- AMS × WMS × Input 三方串联：[分层架构图](17-AMS×WMS×Input分层架构图.md) · [ams-wms-input html](ams-wms-input-architecture-map.html)
- 四大组件能力地图：[Activity](activity-capability-map.html) · [Service](service-capability-map.html) · [Broadcast](broadcast-capability-map-v2.html) · [Provider](provider-capability-map.html)

[全屏打开交互图](input-components-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../input-components-map.html" title="Input 能力地图 · 架构师视角" loading="lazy"></iframe>
</div>

静态资源：同目录 [`input-components-map.html`](input-components-map.html)。
