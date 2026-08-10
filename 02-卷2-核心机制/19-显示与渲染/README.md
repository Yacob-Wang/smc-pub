# 19 · 显示与渲染

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` LTS
>
> **角色**：卷 2 核心机制 · 显示与渲染专题章
>
> **强依赖**：卷 1 §04 Linux Kernel 基础 · 卷 2 §13 进程管理（13.A Framework 进程）· 卷 2 §18 输入系统（焦点管理）· 卷 2 §22 四大组件（Activity / Window）
>
> **不重复**：输入系统（InputDispatcher / 焦点）→ 卷 2 §18；四大组件 Window 创建 → 卷 2 §22.A；本卷 19 章**只讲"显示与渲染"——图形栈合成 + Window 系统管理**。

## 章定位

Android 显示系统是**用户感知最强**的子系统——卡顿、闪屏、TTID/TTFD、首帧延迟，根因 80% 落在 SurfaceFlinger / WindowManager / RenderThread / HWC 这一链条。

本卷 19 章拆 2 个子章：

## 子章导航

### 19.A · 图形栈与合成（8 篇 · 渲染管线）
- A01 图形栈总览：app → WindowManager → SurfaceFlinger → HWC → Display
- A02 SurfaceFlinger 内部：合成 / VSync / Layer 树
- A03 BufferQueue：跨进程图形缓冲机制
- A04 HWUI / RenderThread：硬件加速渲染
- A05 Choreographer / VSync：UI 节奏协调
- A06 HWC（Hardware Composer）：display HAL 抽象
- A07 卡顿（jank）实战：trace + logcat 5 分钟定位
- A08 窗口显示性能：TTID / TTFD 与启动优化

### 19.B · Window 系统（10 篇 · WMS 视角）
- B01 Window 系统总览
- B02 Window 的创建与添加
- B03 WindowContainer 层级体系与窗口组织
- B04 窗口布局与 Insets 计算
- B05 Surface 管理与 SurfaceFlinger 交互
- B06 窗口动画与转场
- B07 WMS 与 Input 焦点管理
- B08 Window 稳定性风险全景
- B09 WMS 锁竞争与 Watchdog
- B10 Window 诊断工具与治理体系

## 整体结构图

```
                ┌────────────────────────────┐
                │  19 · 显示与渲染            │
                │  18 篇正文 + 2 子章        │
                └────────────┬───────────────┘
                             │
                  ┌──────────┴──────────┐
                  │                     │
              ┌───▼────┐         ┌──────▼──────┐
              │ 19.A   │         │  19.B       │
              │ 图形栈 │         │  Window     │
              │  8 篇  │         │  10 篇      │
              │ 合成   │         │  WMS        │
              └────────┘         └─────────────┘
```

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 19.A | 卷 2 §18 | 18 输入系统 | VSync 与 Input 节奏 |
| 19.B | 卷 2 §18 | 18 输入系统 | 焦点管理 |
| 19.B | 卷 2 §22.A | 22.A Activity | Window 由 Activity 创建 |

---

**返回**：[卷 2 核心机制](../index.md)
