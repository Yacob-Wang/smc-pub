---
title: AI Agent 能力地图 · 架构师视角
hide:
  - toc
---

# AI Agent 能力地图 · 架构师视角

站在架构师视角：**AI Agent = LLM 驱动的"目标导向"系统**——把"目标拆解、调用工具、长期记忆、自我反思、安全治理"这 6 件事统一在一个系统里给答案。本页特别把 AI Agent 能力与 **Android 稳定性架构场景**挂钩（智能 ANR 分析 / BugReport 解读 / Perfetto 标注 / dumpsys 解析 / Runbook 自动化），让"通用 AI Agent 知识"在稳定性架构师手里变成"oncall 副驾能力"。

按架构师思维回答五问：

1. **AI Agent 的架构意义** —— 5 大架构责任（认知 / 决策 / 工具 / 记忆 / 治理）+ 与 Android 稳定性的 4 层对接（L1 副驾 → L2 助理 → L3 顾问 → L4 自治）
2. **AI Agent 的同心圆模型** —— LLM 核心 + 4 大支柱（Reasoning / Planning / Tool / Memory）+ 治理层
3. **历史演进** —— 6 段演进（2022 LLM 起步 → 2026 Agent as a Service）
4. **能力总表** —— 12 项能力（带「架构责任」列 + 架构师为什么保留）
5. **架构师决策树** —— 5 个「为什么这么设计」+ 7 大 Android 稳定性场景不可替代性

对齐：卷1·9.3 · 卷2·14 (WMS) · 17 (Input) · 22 · 卷3·27-D02 · E12。

与卷 7 三姐妹篇 + 17 篇互通：

- AMS / WMS / Input 三姐妹篇：[AMS](12-AMS四大组件架构图.md) · [WMS](18-WMS能力地图.md) · [Input](19-Input能力地图.md)
- AMS × WMS × Input 三方串联：[分层架构图](17-AMS×WMS×Input分层架构图.md)
- 四大组件能力地图：[Activity](activity-capability-map.html) · [Service](service-capability-map.html) · [Broadcast](broadcast-capability-map-v2.html) · [Provider](provider-capability-map.html)

[全屏打开交互图](ai-agent-architecture-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../ai-agent-architecture-map.html" title="AI Agent 能力地图 · 架构师视角" loading="lazy"></iframe>
</div>

静态资源：同目录 [`ai-agent-architecture-map.html`](ai-agent-architecture-map.html)。

## 备注

本页是卷 7 第一次"跨域"——跳出 Android 框架本身，讨论"上层智能化"。架构师视角的核心判断：

- **AI Agent 不是替代工程师**——它把"识别模式 + 文本理解"这种工作放大 10-100x
- **L1 副驾已落地**（BugReport 解读 / Perfetto 标注）——大部分团队可以立刻用
- **L2 助理成熟中**（Patch 自动 test / sandbox 跑回归）——2026 年值得投入
- **L3-L4 谨慎**（方案对比 / 自治修复）—— 治理与安全挑战大，先小步试
