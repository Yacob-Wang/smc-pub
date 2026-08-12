---
title: AMS 能力地图
hide:
  - toc
---

# AMS 能力地图

站在架构师视角：**AMS = system_server 内的应用控制平面**。本页不画空洞会合图，而用交互目录回答三问：

1. AMS 提供哪些能力（进程 / 组件 / adj / trim / 杀 / ANR / 门禁 / boot / Binder 桥）
2. 这些能力被谁消费（App · 四大组件 · ATMS/WMS/IMS · PMS · Zygote · LMKD · Binder · Power）
3. 稳定性上怎么咬人（ANR 阈值 · 大锁 · adj 误杀 · trim 漏派发 · boot 阻塞）

对齐：卷1·9.3 · 卷2·13.A · 15.B-B03 · 22 · 卷3·27-D02 · E12。

与 AMS / 四大组件能力地图互通（高密度单页表）：[AMS](ams-components-map.html) · [Activity](activity-capability-map.html) · [Service](service-capability-map.html) · [Broadcast](broadcast-capability-map.html) · [Provider](provider-capability-map.html)

[全屏打开交互图](ams-components-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../ams-components-map.html" title="AMS 能力地图" loading="lazy"></iframe>
</div>

静态资源：[`ams-components-map.html`](ams-components-map.html)。
