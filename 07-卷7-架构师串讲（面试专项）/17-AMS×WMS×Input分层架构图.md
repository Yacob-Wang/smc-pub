---
title: AMS × WMS × Input 分层架构图
hide:
  - toc
---

# AMS × WMS × Input 分层架构图

把 **AMS**（进程/组件调度）· **WMS**（窗口/显示）· **IMS / Input**（输入分发）三条子系统，按 **App · Fwk · Native · Kernel** 四层切片对齐，落到类、结构体和系统调用。一张图回答三个面试/oncall 必问：

- 触摸事件从指尖到 `View.dispatchTouchEvent` 是怎么走的？
- 冷启动首帧（Activity onCreate → 用户看到第一帧）经过谁？
- Input 5s ANR 是谁判的、怎么判的、谁在收尸？

对齐：卷 1·9 · 卷 2·14 (WMS) · 17 (Input) · 22 (四大组件) · 卷 5·13 (ANR) · 卷 7·01/04/12。

与卷 7 其它架构图互通（高密度单页表 / 视觉图）：

- [AMS 能力地图](12-AMS四大组件架构图.md) · [AMS html](ams-components-map.html)
- [Binder 分层架构图](08-Binder分层架构图.md) · [Binder html](binder-architecture-map.html)
- [IO 分层架构图](10-IO分层架构图.md) · [IO html](io-architecture-map.html)
- [内存分层架构图](11-内存分层架构图.md) · [内存 html](memory-architecture-map.html)
- [cgroup × oomadj](09-cgroup-oomadj-CPU-IO调度组串联图.md) · [cgroup html](cgroup-oomadj-cpu-io-map.html)

[全屏打开交互图](ams-wms-input-architecture-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../ams-wms-input-architecture-map.html" title="AMS × WMS × Input 分层架构图" loading="lazy"></iframe>
</div>

静态资源：同目录 [`ams-wms-input-architecture-map.html`](ams-wms-input-architecture-map.html)。
