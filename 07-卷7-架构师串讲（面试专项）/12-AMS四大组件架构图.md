---
title: AMS 能力地图 · 架构师视角
hide:
  - toc
---

# AMS 能力地图 · 架构师视角

站在架构师视角：**AMS = Android 的「应用控制平面」**——system_server 内 12 项核心服务的总指挥，把"谁活着、谁能起、谁重要、谁该被劝、谁该被杀、谁卡了"这 6 件事统一在一个进程里给答案。本页不只画能力目录，而是按架构师思维回答五问：

1. **AMS 在 Android 中的架构意义** —— 5 大架构责任（户口 / 调度 / 治理 / 稳定 / 启动）+ single point of failure
2. **AMS 在 system_server 内的位置** —— 与 WMS/PMS/IMS/NMS/LMKD/Power 的边界（同心圆模型）
3. **历史演进** —— 5 代演进 = 5 次「把控制拆细」的工程决策（Froyo → Q/R 关键分水岭 → AOSP 17）
4. **能力总表** —— 12 项能力（带「架构责任」列 + 架构师为什么保留）
5. **架构师决策树** —— 5 个「为什么这么设计」+ 5 大不可替代性论证

对齐：卷1·9.3 · 卷2·13.A · 15.B-B03 · 22 · 卷3·27-D02 · E12。

与卷 7 同族互通：

- AMS / WMS / Input 三方串联：[AMS×WMS×Input 分层架构图](17-AMS×WMS×Input分层架构图.md)
- 四大组件能力地图（高密度单页表）：[Activity](activity-capability-map.html) · [Service](service-capability-map.html) · [Broadcast](broadcast-capability-map-v2.html) · [Provider](provider-capability-map.html)

[全屏打开交互图](ams-components-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../ams-components-map.html" title="AMS 能力地图 · 架构师视角" loading="lazy"></iframe>
</div>

静态资源：[`ams-components-map.html`](ams-components-map.html)。
