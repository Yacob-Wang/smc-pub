# 第 24 章　Perfetto 全栈使用

> **所属卷**：卷 3　调查工具
> **章定位**：AOSP 17 默认 tracing——架构 / 抓取 / SQL 判读 / 场景 Tag / statsd 联动。
> **工程基线**：AOSP 17.0.0_r1 + Linux 6.18 GKI + Pixel 7/8

## 核心子节

- 24.1 Perfetto 架构：Producer / Consumer / traced
- 24.2 核心实现：数据源 / TraceConfig / 共享内存
- 24.3 与 statsd 联动：触发器与自动抓取
- 24.4 定制化实战：ANR 后自动抓取 trace
- 24.5 演进与 Google 未来规划
- 24.6 全栈 Tag 体系：ftrace / atrace / Perfetto 三层统一视角 + 场景实战

## 本章小结

Perfetto 是 AOSP 17 稳定性调查的默认入口——不会选 Tag、不会写 SQL，就只用到了它三成能力。

---

**状态**：✅ 已有 6 篇（01–06）
**生成**：手写对齐（取代 sync_book_index 旧 31 章骨架）
