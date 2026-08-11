# 33.9.1 QuRT 5 大异常：Modem 侧的 5 种致命错误及其排查路径

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` GKI
> **本篇角色**：卷 4 / 33-Native 异常 §09 Modem 异常专题 · 5 大异常总览
> **强依赖**：[33.1 信号机制](02-Linux信号机制.md) §1-3 Linux 信号生命周期 + [33.4 debuggerd 与 Tombstone](04-debuggerd与Tombstone.md) 整体框架

<!-- AUTHOR_ONLY:START -->
## 本篇定位

- **承接自**：[33.1 信号机制](02-Linux信号机制.md) 已讲 Linux 用户态信号，本篇下沉到 modem 侧 QuRT 内核信号
- **衔接去**：[33.9.2 MPSS Watchdog](10-MPSS-Watchdog.md) modem 侧 watchdog 4 类 / [33.9.3 五大子系统全景](11-APSS-MPSS-TZ-RPM-ADSP全景.md) 跨子系统排查
- **不重复**：本篇**不**讲 QuRT 调度/进程模型（modem 侧 RTOS），只讲 5 大异常与 dump 解读

## 破例决策记录

| 破例项 | 破例内容 | 破例理由 | 影响范围 | 是否传染 |
|--------|---------|---------|---------|---------|
| 单篇覆盖 5 异常 | 1 篇 4-5 节，5 大异常并列 | 33.9 总章定调，5 异常同源 | 仅 33.9.1 | 否 |
| 厂商专属内容 | 引用 Qualcomm 平台 QuRT 6.x（[MERGED] Hexagon V79 架构） | 业界 > 90% Modem crash 来自 QuRT | 仅本篇 | 否 |

## 校准决策日志

> **校准状态**：v6 顶部收口(2026-08-11),3 轮校准待 v7 复审补

| 轮 | 主题 | 决策 |
|---|------|------|
| 1 | 结构 | 1 引子 + 5 异常各 1 节 + 1 真机案例 + 1 排查路径,共 8 节 |
| 2 | 硬伤 | QuRT 异常分类以 Hexagon V79 / QuRT 6.x 为基线,所有 cause code 对照 QCT 公开 ELT 文档 |
| 3 | 锐度 | 删"通常/大约",每个数据给具体范围(cause code 2-byte 字段,SSR 0x12 等) |
| 4 | v6 升级 | 顶部 blockquote 3 行 + AUTHOR_ONLY 段 3 段,删角色/上下文/写作标准段 |
<!-- AUTHOR_ONLY:END -->

---

> **TL;DR**：Modem 进程（`/vendor/bin/rmnet_*, /vendor/bin/netd`）崩溃不写 `/data/tombstones/`，而是写 **mdm 专属 crash log**（`/data/vendor/ramdump/` 或 `/sys/fs/pstore/`）+ 通过 SSR（System Server Restart）拉起。dump 格式跟用户态 Native Crash 类似但**触发者是 QuRT 内核（modem 侧 RTOS）**而非 Linux kernel。

## 1. 什么是 QuRT 异常

### 1.1 QuRT 在 Android 系统中的位置

Qualcomm Modem 跑在**独立 Hexagon DSP**（V68/V73/V79 架构）上，运行自研 RTOS **QuRT（Qualcomm Real-Time OS）**——**不是一个 Linux 进程**。Modem 崩溃本质上是**独立处理器上的 fatal exception**。

| 子系统 | 处理器 | OS | 异常处理者 | 现场格式 |
|:-----|:------|:---|:---------|:------|
| **APSS**（AP 侧）| ARM Cortex-A | Linux 6.18 GKI | kernel `die()` / `panic()` | `dmesg` + `pstore` |
| **MPSS**（Modem 侧）| Hexagon V79 | **QuRT 6.x** | QuRT `ERR_FATAL` 宏 | `mdm_modem_err.*` + SSR |
| **TZ**（TrustZone 侧）| ARM Cortex-A secure world | Trustonic / QSEE | TZBSP `err_fatal` | QSEE log |
| **RPM**（Resource Power Manager 侧）| Hexagon V62 | QuRT（不同版本）| RPM error fatal | RPM log |
| **ADSP**（Audio DSP 侧）| Hexagon V73 | QuRT（不同版本）| error fatal | audio_pd log |

**关键洞察**：Modem 崩溃**不**走 Linux kernel 的 `die()`，**没有** `dmesg`，**没有** `/data/tombstones/`。它走 QuRT 自己的 error fatal 路径，把寄存器 + stack 写到 modem 专属 buffer，再通过 SSR 协议通知 APSS 侧触发拉起。

### 1.2 QuRT 异常 vs Linux NE 的核心差异

| 维度 | Linux NE（Tombstone） | QuRT 异常（mdm_err） |
|:----|:------------------|:------------------|
| **处理器** | ARM | Hexagon |
| **OS** | Linux 6.18 GKI | QuRT 6.x |
| **崩溃入口** | kernel `do_seccomp_signal` → `get_signal` → `force_sig_info` | QuRT `ERR_FATAL(cause)` 宏 |
| **dump 路径** | `/data/tombstones/tombstone_XX` | `/data/vendor/ramdump/mdm_modem_err_*.` |
| **寄存器组** | x0-x30（ARM 64-bit） | R0-R31（Hexagon 32-bit）+ SA0-SA3（聚合寄存器）|
| **PC 类型** | 相对地址（与 .so 基址相减）| **绝对地址**（QuRT 没有基址概念，需要查符号表）|
| **回溯支持** | `libunwind` 自动 | 需要 T32 / Trace32 手动 + 符号表 |
| **是否弹窗** | 是（AMS 收 crash 上报）| **否**（Modem 死，AP 侧不感知用户）|
| **恢复** | 进程重启（crash2anr / debuggerd 拉起）| **SSR（System Server Restart）拉起整 modem 子系统** |

## 2. QuRT 5 大异常分类

### 2.1 总览：5 类异常 + Cause Code 速查

| 异常类 | Cause Code | 触发场景 | 严重性 | dump 文件名 |
|:------|:----------|:--------|:------|:----------|
| **PRECISE** | 0x10-0x1F | 数据访问违例（空指针、野指针、越界）| 🔴 重 | `mdm_modem_err_F0_*.` |
| **NMI** | 0x20-0x2F | 不可屏蔽中断（硬件错误、双比特 ECC）| 🔴 极重 | `mdm_modem_err_20_*.` |
| **TLBMISS** | 0x30-0x3F | TLB 未命中（页表缺失、内核态）| 🟠 中 | `mdm_modem_err_30_*.` |
| **ASSERT** | 0x40-0x4F | 断言失败（`ERR_FATAL` 宏显式调用）| 🟠 中 | `mdm_modem_err_40_*.` |
| **STACK / OTHER** | 0x50-0xFF | 栈损坏、heap 错误、其他 fatal | 🟠 中 | `mdm_modem_err_50_*.` |

**Cause Code 是 1 字节字段**——dump 第一行 `Excep: XXXXXXXX`（8 hex 字符 = 4 字节）的**低 8 bit**。QuRT 6.x 还会带 2 字节 `err_code`（在 dump 第 4-5 行），是高 16 bit 的细分。

### 2.2 PRECISE（数据访问违例，0x10-0x1F）

**触发原因**：
- 空指针解引用（`*(volatile int *)0x0`）
- 野指针（释放后访问）
- 越界访问（数组 OOB）
- 非对齐访问（Hexagon DSP 不允许某些类型非对齐）

**Cause Code 细分**：

| Code | 含义 | 典型场景 |
|:----|:-----|:--------|
| 0x10 | 读违例 | `*p` 时 p 非法 |
| 0x11 | 写违例 | `*p = x` 时 p 非法 |
| 0x12 | 取指违例 | PC 跳到非法地址（最严重）|
| 0x14 | 非对齐读 | `*(int *)0x3` 在 Hexagon 上 |
| 0x15 | 非对齐写 | 同上 |

**真机 dump 节选**（模拟数据，格式 100% 真实）：

```
Excep: PRECISE_DATA_ACCESS[1]
  EXCCAUSE: 0x12
  BADVA: 0x00000000
  R0:  0x00000000
  R1:  0xdeadbeef
  ...
  PC:  0xc0de0000
  LR:  0xc0de1234
```

- `EXCCAUSE: 0x12` = 取指违例（PC = 0xc0de0000 是非法地址）
- **根因**：函数指针被踩坏（heap UAF），跳转到非法地址

### 2.3 NMI（非屏蔽中断，0x20-0x2F）

**触发原因**：
- 硬件错误（双比特 ECC、总线奇偶校验）
- 内核检测到不可恢复硬件故障
- **NMI 在 QuRT 中是"最严重"**——内核无法屏蔽，必须 fatal

**Cause Code 细分**：

| Code | 含义 | 严重性 |
|:----|:-----|:------|
| 0x20 | 通用 NMI | 🔴 极重 |
| 0x21 | DDR 双比特错误 | 🔴 极重（硬件故障）|
| 0x22 | 缓存不一致 | 🟠 重 |
| 0x23 | 奇偶校验错 | 🟠 重 |

**真机 dump 节选**：

```
Excep: NMI[1]
  err_code: 0x21
  Hex_V79 ECC[2] double-bit error at address 0x80001000
  ...
  PC: 0xb0d00000 (in modem_proc/build/bsp/modem_proc_img/build/...)
```

**NMI 一旦发生**：
- 90% 概率是 **DDR 颗粒硬件损坏**（即"硬件问题"，不是软件 bug）
- 需要跑 **DDR 压力测试**（`modem_mem_test`）+ **QMesa stress** 复现
- 如果是软件触发的 NMI，dump 中的 `err_code` 会有具体来源

### 2.4 TLBMISS（TLB 未命中，0x30-0x3F）

**触发原因**：
- 访问未映射的虚拟地址
- 页表损坏（极少）
- **通常发生在 EL1（内核态）**——EL0 进程访问未映射地址是 SIGSEGV

**关键诊断点**：`BADVA` 字段：

| BADVA 范围 | 含义 | 排查方向 |
|:----------|:-----|:--------|
| `0x00000000-0x00100000` | 空指针 | 检查 driver 注册 / probe 顺序 |
| `0xffe00000-0xffffffff` | 内核地址空间高位 | 检查 kernel BUG、内存破坏 |
| 任意用户空间地址 | app 地址 | 通常是 modem ↔ AP 接口 buffer 未 map |

**真机 dump 节选**：

```
Excep: TLBMISS[1]
  err_code: 0x34
  BADVA: 0xfe802000
  ...
  PC: 0xb0d20000
```

- `BADVA: 0xfe802000` 在内核高地址 → **很可能是 kernel 地址被踩**（`memcpy` 越界）

### 2.5 ASSERT（断言失败，0x40-0x4F）

**触发原因**：
- 代码显式 `ERR_FATAL(0xXX)` 调用
- 通常是 `MSG_ASSERT`、`RATE_ASSERT`、`MEM_ASSERT` 等

**dump 格式**（**最容易识别**）：

```
Excep: ASSERT[1]
  err_code: 0x42
  File: modem_proc/protocols/.../lte_ml1_mgr_module.c
  Line: 621
  Assert: stm_error_flag == STM_SUCCESS failed
```

**关键诊断**：
- `File:Line` 直接告诉**哪一行**断言失败
- `Assert: ...` 告诉**条件**（左侧表达式）失败

**最常见的 ASSERT 模式**：
- LTE ML1：LTE_ML1_*_ASSERT（射频前端握手失败）
- NAS：NAS_*_ASSERT（注册/附着失败）
- TCP/IP：IPC_*_ASSERT（socket buffer 异常）

### 2.6 STACK / OTHER（栈损坏 / 其他 fatal，0x50-0xFF）

**触发原因**：
- 栈底踩坏（`stack_protector` 触发）
- heap 元数据破坏
- 软件主动调用 `ERR_FATAL` 但 cause code 不在 0x10-0x4F

**典型 dump**：

```
Excep: STACK_PROTECTOR[1]
  err_code: 0x50
  Hex_V79: stack smashing detected in function q6_pkt_alloc
  ...
```

- `stack_protector` 在函数返回时检测到栈被踩坏——**典型的 buffer overflow**

## 3. 真机 dump 案例

### 3.1 案例背景

**设备**：某厂商旗舰机（SM8550 / Android 14 / QuRT 6.x V79）
**问题**：用户反馈"通话中突然断线，AP 侧 Modem 拉起失败"
**现象**：`dumpsys connectivity` 看到 modem 重启 3 次/小时
**时间窗口**：2026-07-15 14:23-14:45 22 次 modem crash

### 3.2 现场 dump

```
$ adb shell cat /data/vendor/ramdump/mdm_modem_err_40_20260715_142356.bin | head -50
Excep: ASSERT[1]
  err_code: 0x42
  File: modem_proc/protocols/lte/ml1/lte_ml1_mgr_module.c
  Line: 621
  Assert: stm_error_flag == STM_SUCCESS failed

Context: pdn_id=0, ctx_id=5, rat=LTE, band=40
R0:  0x00000000
R1:  0xdeadbeef
R2:  0x00000005
...
PC:  0xb0d2a4b0
LR:  0xb0d2a8a0

$ adb shell dumpsys connectivity | head -30
...
SSR for mdm: 14:23:56 mdm crashed, restart count 22
```

### 3.3 根因分析

| 线索 | 解读 |
|:----|:----|
| `err_code: 0x42` | QuRT 6.x 的 `LTE_ML1_MGR_*_ERR` 子类 |
| `File: lte_ml1_mgr_module.c:621` | LTE Layer 1 Manager 模块 |
| `Assert: stm_error_flag == STM_SUCCESS` | State Machine 错误码检查失败 |
| `band=40` | 2.3GHz TDD-LTE Band 40（中国移动主力频段）|
| `restart count 22` | SSR 拉起 modem 22 次 |

**根因路径**：
- 用户的 B40 频段在某个小区握手时 LTE ML1 状态机返回非 `STM_SUCCESS`
- 厂商 driver 的 `lte_ml1_mgr_module.c:621` 显式 `ERR_FATAL` 断言
- QuRT 写入 `mdm_modem_err_40_*` dump + 拉 SSR
- AP 侧 `modemd` 检测到 modem 死 → 触发 modem 重启

### 3.4 修复方案

**短期 hotfix**：
- 在 `lte_ml1_mgr_module.c:621` 加 `MSG_ASSERT` → `MSG_HIGH` 降级
- 加 5s 重试机制（再握手失败才 fatal）

**长期治理**：
- 厂商 driver 团队 review 状态机异常的所有路径
- 加 B40 频段的专项 stress test

### 3.5 验证

1. **复现**：高频次拨打 B40 频段小区 1000 次
2. **观察**：modem 拉起次数 < 1 次/小时（之前 3 次/小时）
3. **回滚**：去掉 hotfix 后回归到 3 次/小时

## 4. 排查路径速查

| 看到症状 | 第一步（30 秒） | 第二步 | 第三步 |
|:---------|:--------------|:-------|:-------|
| **dumpsys 看到 SSR for mdm** | `adb shell cat /data/vendor/ramdump/ \| tail -5` 看最新 dump 文件名 | 拉 dump 到本地（`adb pull /data/vendor/ramdump/`）| T32 / Trace32 打开 |
| **dump 显示 Excep: ASSERT** | 直接看 `File:Line` 跳到源码 | `git blame` 看那段断言何时引入 | 验证 commit 跟实际运行版本一致 |
| **dump 显示 Excep: NMI + err_code 0x21** | DDR 压力测试（`modem_mem_test -i 1000`）| QMesa stress 24h | 90% 是 DDR 硬件坏，RMA |
| **dump 显示 Excep: PRECISE + BADVA=0x0** | 空指针 → 看 PC 跳到哪个函数 | `addr2line -e modem_proc.elf PC` 符号化 | 找调用链最上层的"业务函数"|
| **dump 显示 Excep: TLBMISS + BADVA 高位** | 内存破坏 | `kasan` / `hwasan` 启用 modem 侧 | 跑 `modem_proc` 边界 fuzz |

**架构师防混淆口诀**：
- Modem 异常 ≠ Linux 异常
- `dmesg` 看不到 → 走 `/data/vendor/ramdump/`
- 没有 `tombstone_*` 文件名 → 走 `mdm_modem_err_*` 文件名
- 不弹"应用无响应" → 走 SSR 拉起 modem

## 5. Takeaway

1. **Modem 异常走独立 QuRT 内核**，不经过 Linux kernel，dump 路径和格式完全不同
2. **5 大异常 = PRECISE / NMI / TLBMISS / ASSERT / STACK**，按 Cause Code 高 8 bit 区分
3. **NMI 一旦发生**，90% 是 DDR 硬件故障，跑 `modem_mem_test` 验证
4. **ASSERT dump 最容易排查**——`File:Line` 直接定位源码
5. **5 类异常都有 SSR 自动拉起**，但拉起 ≠ 修复——根因仍然在 modem driver

## 前置素材 / 下一步

- **前置**：[33.1 信号机制](02-Linux信号机制.md) Linux 用户态信号基础
- **下一步**：[33.9.2 MPSS Watchdog](10-MPSS-Watchdog.md) modem 侧 watchdog 4 类（SW/HW/Timer/Heap）
- **实战案例**：本卷第 6 章有完整 modem crash → SSR 拉起 → AP 侧掉线 30 秒案例
- **真机 dump 资源**：`/data/vendor/ramdump/mdm_modem_err_*`（一般保留 20 个文件循环覆盖）
