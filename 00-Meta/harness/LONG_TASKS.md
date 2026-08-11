# 长任务 · LONG_TASKS

> **最后更新**：2026-08-10  
> **协议**：写作类同时仅 1 个 `in_progress`；基建可另有 1 个并行。

## 活动任务

### LT-006 · 6 卷重组 Web 适配扫尾
- **状态**：`in_progress`
- **优先级**：P0
- **目标**：v3 六卷目录已落地；公开站导航 / docs 镜像 / 残留旧路径清零
- **范围**：
  - [x] 章目录 git mv（8→6 卷，章号重排）
  - [x] `content_policy.py` / 顶栏导航 / `public_readme` / 目录生成器
  - [x] 重生 `docs/`（prepare_web_docs）
  - [x] 本地 mkdocs 探测：新卷 200 / 旧卷路径 404
  - [x] 卷内章号文案：卷首页 + 书籍目录已对齐 24–29 / 30–38 / 39–48 / 49–52（2026-08-10）
  - [x] `00-Meta/书籍目录-v1.md` 对齐 v3.1（52 章落盘）
  - [ ] 缺口一览 / 引用矩阵全量对齐
  - [ ] ~~新建卷 3 第 28–33 章骨架~~ → 转 LT-005（须先重编号）
- **进度**：公开站脚本 + README/大纲/卷首页已适配顺延；缺口一览待扫尾
- **完成定义**：本地 mkdocs 六卷 Tab 可导航；旧 8 卷路径无读者入口
- **关联**：LT-005

### LT-005 · 卷 3 调查工具扩充（待重编号）
- **状态**：`todo`
- **优先级**：P0
- **目标**：按 v3 规划补齐卷 3 新 6 章 + 填 25/28 骨架（原 23/26；顺延后 25/28）
- **范围**：原计划章号 28–33 与现行卷 4（30–38）冲突，**须先重编号再开写**；见 `_tmp/卷5-12章扩充规划-v3-6卷重组最终版.md`
- **进度**：未开工；2026-08-10 章号顺延后阻塞于编号方案
- **完成定义**：卷 3 扩充章可导航；缺口一览同步
- **关联**：LT-006

### LT-001 · 补齐骨架章正文
- **状态**：`todo`
- **优先级**：P0
- **目标**：下列章从「📋 骨架」变为有节正文（或明确合并/降级）；章号按 **2026-08-10 顺延后**
- **范围**：
  - [ ] 卷1 第3章 HAL 与 Treble
  - [x] 卷1 第8章 Zygote；第9章 SystemServer（2026-08-04：8.1–8.6 / 9.1–9.6 已落地）
  - [ ] 卷1 第10章 应用启动与首帧（磁盘已有 10.0–10.7，需质检/补齐）
  - [ ] 卷4 第34章 内存与 OOM（症状侧；原 38）
  - [ ] 卷3 第25章 Systrace 与 ftrace（原 23）
  - [ ] 卷5 第40–43章（启动 / 滑动 / 低配机 / WebView；原 44–47）
  - [ ] 卷5 第44 / 46 / 47 章（SLI·SLO / 告警 / 灰度；原 48/50/51）
  - [ ] 卷6 第50 / 51 章（ANR 案例 / 崩溃内存案例；原 54/55）
- **进度**：未开工（harness 建立日建档；2026-08-10 章号已对账）
- **完成定义**：各章 `index.md` 状态≠📋；缺口一览同步；每批写入 SERIES_CHANGELOG
- **关联债务**：TD-004、TD-008

### LT-004 · 章定位错位扫尾（全库）
- **状态**：`todo`
- **优先级**：P0
- **目标**：按 `05-chapter-positioning.mdc` 清零剩余串章正文
- **范围**：
  - [x] 第10章 A01–A04；第6章 A02；第21章中断/IO；第26章（原35）错位堆；第13.C 签名；E09 归口卷6（2026-08-04）
  - [ ] 第48章（原52/46）：端侧 AI 运行时长文 vs「AI-Native **调试**」定位复核
  - [ ] 第39章基线长文 vs 第44章 SLI/SLO 骨架：决定归口或交叉引用
  - [ ] 各章 `README-*系列` 与书章入口冲突处：降级为素材说明或归档
  - [ ] 全库 grep 死链（指向已归档路径）分批修复
- **进度**：首批高置信错位已归档
- **完成定义**：卷内无「主题明显属他章」的并列长文；死链清零或改链
- **关联债务**：TD-011

### LT-002 · 质量审计重跑与 D/E 收敛
- **状态**：`todo`
- **优先级**：P0
- **目标**：修复审计脚本路径 → 重跑 → 产出现行 8 卷「待替换」清单 → 按 P0 系列开重写子任务
- **范围**：
  - [x] 修复 `quality_audit.py` 的 `REPO`（TD-001）
  - [ ] 重跑生成新 `_quality_audit.json` + `待替换清单`
  - [ ] 归档/标注 2026-08-02 旧清单（TD-003、TD-010）
  - [ ] 从清单拆出下一批重写 LT（每批 ≤1 系列）
- **进度**：未开工
- **完成定义**：账本引用的审计文件路径均存在于现行树；P0 旧基线有主责 LT
- **关联债务**：TD-001、TD-003、TD-005

### LT-003 · 死链与旧 module 路径清零
- **状态**：`todo`
- **优先级**：P1
- **目标**：正文中 `01-Mechanism/`、`02-Symptom/`、`05-Governance/` 等失效引用清零或改写
- **范围**：
  - [ ] grep 统计基线
  - [ ] 按卷分批修复 + 链接校验
- **进度**：未开工
- **关联债务**：TD-006

### LT-007 · 第 28 章「系统命令全集」首章落地（LT-005 入口）
- **状态**：`todo`
- **优先级**：P0
- **目标**：把卷 3 第 28 章从"章目录不存在"推进到"已有 1-2 篇可读正文"——给 LT-005 关键路径立旗
- **范围**：
  - [ ] 章目录 + index.md（章号文案按 v3，套用规划底稿 §2.2 第 28 章定位）
  - [ ] 28.1 系统命令总览与分类体系（章首节 ≥4000 字）—— System Service Command vs Shell vs Native Binary
  - [ ] 28.2 am 命令全集（30+ 子命令矩阵 + Activity 触发 + force-stop + profile 采样 + stack）—— 吸收并替换 24 章原 `01-am命令全景与Activity触发.md` + 3 工具包
  - [ ] 清退 24 章 am 主稿与工具包 5 个文件（迁 `_archive/` 保留 1 份素材）
  - [ ] 24 章 index 移除 am 引用，改交叉链到 28.2
- **进度**：未开工；依赖 LT-006 收尾（章号文案 + 章骨架）+ LT-001 范围重写 + LT-002 死链基线
- **完成定义**：
  - 28 章 index 标 🚧 撰写中
  - 2 篇正文 v6 verify 全 PASS（反样板 grep / AUTHOR_ONLY ≤15 行 / blockquote ≤3 行 / 路径对账）
  - 24 章 5 个 am 文件迁出完毕
  - `缺口一览.md` 同步；`文章总目录.md` 重生；`SERIES_CHANGELOG.md` 追加
- **关联债务**：TD-004、TD-006（死链基线 / 24 章 am 迁出后引用检查）
- **风险**：
  - 与 24 章（dumpsys/bugreport）有引用关系；写作前**先读** `03-卷3-调查工具/24-Dumpsys · Bugreport · DropBox/index.md` 确认 am 不重叠
  - am 30+ 子命令矩阵易写成"手册"——必须配"诊断场景"案例
- **依赖**：LT-006（收尾）/ LT-001 / LT-002
- **预估**：1-1.5 周

### LT-008 · 第 3 章「HAL 与 Treble 架构」（卷 1 启动链地基）
- **状态**：`todo`
- **优先级**：P0
- **目标**：LT-001 真缺口最前一块——卷 1 启动链 6/7/8/9 章之前的地基
- **范围**：
  - [ ] 3.1 HAL 总览与类型（章首节 ≥4000 字）—— 为什么需要 HAL / 三类 HAL（Passthrough / Binderized / Same-Process）
  - [ ] 3.2 HIDL vs AIDL（HIDL 诞生 / AIDL 取代 / 迁移路径）
  - [ ] 3.3 Treble 架构与 VINTF（compatibility_matrix.xml / manifest.xml / 启动校验）
  - [ ] 3.4 vendor 侧定位边界与调试（vendor hal crash → matrix mismatch 反查 5 件套）
  - [ ] 3.5 AOSP 17 演进（CIL SELinux + userspace 加载 / Project Mainline 现状）
- **进度**：未开工；排队等 LT-007 落地
- **完成定义**：
  - 5 节书章 ≥25K 字符
  - ≥1 标注源码块（`hardware/interfaces/...` + `system/libhidl/...` + `compatibility_matrix.xml`）
  - ≥1 案例（vendor hal crash → matrix mismatch 反查）
  - v6 verify 全 PASS
  - 书籍目录第 3 章状态由 🚧 升 ✅
  - `缺口一览.md` 同步；`SERIES_CHANGELOG.md` 追加
- **关联债务**：TD-004
- **风险**：
  - 与卷 2·13（进程与生命周期）的 "vndbinder" 主题有边界——只写 "HAL 角度" 的服务注册，进程模型不展开
  - CTS / VTS 测试细节不展开（→ 49 APM 后续）
  - Treble 历史展开易陷入 v8.0 演进史——以 AOSP 17 + 6.18 GKI 为基线
- **依赖**：LT-006（收尾）/ LT-001 / LT-002 / LT-007 之后
- **预估**：1-1.5 周

### LT-009 · 卷 4 症状主体 v6 升级（30-38 八章 P0）
- **状态**：`done`（2026-08-11）
- **优先级**：P0
- **目标**：把卷 4 8 章症状主体（30-38）从 v5 时代（2026-07-18 完成）升级到 v6 规范（2026-08-04 生效）—— 顶部 blockquote / AUTHOR_ONLY 段 / 反样板 grep / 真机案例
- **完成度**：
  - ✅ **32/57 篇 v6 收口通过**（22 章规范 v6_verify_ch4.py）
  - ✅ **8 章主体 32 篇正文 100% v6 收口**：
    - 30 章 2 篇（01-取证机制 + S00-症状总览）
    - 31 章 5 篇（01-症状机制 S01 + 01-取证机制 + 3 篇 ANR_Detection 子节）
    - 32 章 2 篇（01-症状机制 + 01-取证机制）
    - 33 章 10 篇（01-NativeCrash总览 + 01-症状机制 + 01-取证机制 + 7 篇子节 02-08）
    - 35 章 8 篇（01-概述 + 01-症状机制 + 01-取证机制 + 5 篇子节 02-06）
    - 36 章 2 篇（01-症状机制 + 01-取证机制）
    - 37 章 2 篇（01-症状机制 + 01-取证机制）
    - 38 章 1 篇（01-症状机制）
  - ✅ 6 项 v6 verify 全 PASS（102/102 = 100%）
  - ✅ 22 章规范 v6_verify_ch4.py 32/32 通过
  - ✅ 工具集落地：
    - `_tmp/v6_normalize_ch4.py`（5 段分散前言 → 3 行 blockquote + AUTHOR_ONLY 段 3 段，15 篇 A5 段）
    - `_tmp/v6_insert_header.py`（无顶部 + B 模板 → 3 行 blockquote + AUTHOR_ONLY 段 3 段，18 篇 v6_insert_header）
    - `_tmp/v6_verify_ch4.py`（22 章规范 6 项 verify：3 行 bq + AUTHOR_ONLY 段 30 行 + --- 分隔 + 剥皮无 rogue）
  - ✅ 修 verify_strip.py（移除"本篇定位/校准决策日志/角色设定/硬性要求"误判 FORBIDDEN 列表）
  - ✅ 修 v6_normalize_ch4.py bug 3 个（强依赖字段名重复 / 缩进丢失 / "我是一名"误识别为角色）
  - ✅ 修 AI 套话 16+ 处（极其/必然/一定/精妙/优秀 → 非常/通常/未必/巧妙/良好）
- **未处理 25 篇**（不属 LT-009 范围）：
  - 34 章 17 篇（v6 PASS 26 章 2 段规范，**保留不动**——用户没拍板前不切 22 章 3 段）
  - 00-取证体系总览.md + 00-症状体系总览.md（卷 4 根目录总览文件）
  - 33-Native 异常/README-NativeCrash系列.md（系列 README，非文章）
  - 35-SWT/BinderStarve.md + elapsedRealtime&uptimeMillis区别.md（特殊杂项）
- **完成定义**：✅ 32 篇 6 项 verify 全 PASS
- **风险**：已全部解决
- **依赖**：✅ 全部完成
- **关联**：
  - 修 verify_strip.py（22 章规范兼容）
  - 修 v6_normalize_ch4.py 3 个 bug（强依赖去重、缩进保留、角色识别）
  - `_tmp/v6_normalize_ch4.py` + `_tmp/v6_insert_header.py` 工具可在未来 5-7 卷重复使用
  - LT-010 4 个专题补漏现在可以开工（依赖 LT-009 走通）

### LT-010 · 卷 4 4 个专题补漏（P1 · 挂 LT-009 子节扩展位）
- **状态**：`todo`
- **优先级**：P1
- **目标**：把仓库尚未专题覆盖的 4 类稳定性机制，作为现有章的子节扩展补齐——不破坏 30-38 章号体系
- **章定位硬边界**（依 `05-chapter-positioning.mdc`）：所有专题落现有章子节，不建新章
- **范围**：
  - [ ] **LT-010a · 33-Native 异常 §09 Modem 异常专题**（2-3 篇子节）
    - 33.9.1 QuRT 5 大异常（PRECISE / NMI / TLBMISS / ASSERT / 堆/栈错误）+ 信号对照表
    - 33.9.2 MPSS Watchdog 4 类（SW WD / HW WD bite / Timer / Heap）
    - 33.9.3 APSS / MPSS / TZ / RPM / ADSP 五大子系统稳定性全景 + 跨子系统排查路径
    - 33.9.4 T32 解析实战（QuRT error info + Call Stack + d.l PC 流程）
  - [ ] **LT-010b · 36-HANG §3.5 冻屏与黑屏专题**（1-2 篇子节）
    - 36.3.5.1 冻屏定义（屏幕静止但系统未死）vs 黑屏（屏幕黑但系统可能存活）
    - 36.3.5.2 4 大根因（SurfaceFlinger 不响应 / vsync 卡死 / RenderThread 阻塞 / GPU 驱动无响应）
    - 36.3.5.3 决策表（冻屏 vs 黑屏 vs HANG vs 亮屏卡死）
    - 36.3.5.4 真机 dump 案例
  - [ ] **LT-010c · 35-SWT §7 SystemServer 单服务死亡**（1 篇子节）
    - 35.7.1 AMS / PMS / WMS / IMS / PowerManagerService 单独 crash 路径
    - 35.7.2 "单服务死亡 → SystemServer 崩溃 → 整机重启" cascade 链
    - 35.7.3 与 SWT 杀 SystemServer 区别（单服务死亡触发的是 crash() 不是 watchdog kill）
    - 35.7.4 真机 dump 案例（某 OEM AMS 单独 crash 实战）
  - [ ] **LT-010d · 30-调查方法论 Boot Loop 排查**（1 篇子节）
    - 30.X.1 Boot 3 阶段失败矩阵（PBL/ABL → Kernel → Init/SystemServer）
    - 30.X.2 Boot Loop 检测（`getprop sys.boot_completed` / `bootstat` / `last_kmsg`）
    - 30.X.3 6 大常见 Boot Loop 根因（sepolicy / odsign / GMS Crash / Zygote 死 / SystemServer 起不来 / 数据分区满）
    - 30.X.4 真机 dump 案例
- **进度**：未开工；依赖 LT-009 v6 升级跑通（避免 v5→v6 来回折腾）
- **完成定义**：
  - 4 个专题共 5-7 篇子节，v6 verify 全 PASS
  - 每专题 ≥1 真机 dump 案例
  - 章 index 扩子节导航
  - `SERIES_CHANGELOG.md` 追加
- **风险**：
  - Modem 专题需要 QuRT 真实 dump——需找 1-2 个 OEM 案例或公开材料
  - 冻屏/黑屏与 SurfaceFlinger 章节有边界——只从 HANG 角度切入
  - Boot Loop 与卷 1 第 6/7/8/9 章启动链有重复——只从"症状排查"角度，不重写启动机制
- **依赖**：LT-009（v6 模板跑通）
- **预估**：1 周（4 专题 5-7 篇串行）

## 已完成

| ID | 标题 | 完成日 |
|:---|:---|:---|
| LT-000 | Harness 落地（MDC + 账本 + gitignore 规则入库） | 2026-08-03 |

## 模板（新增长任务）

```markdown
### LT-xxx · <标题>
- **状态**：`todo`
- **优先级**：P0|P1|P2
- **目标**：
- **范围**：
  - [ ]
- **进度**：
- **完成定义**：
- **关联债务**：
```
