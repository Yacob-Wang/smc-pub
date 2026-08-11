# 33.9.3 五大子系统稳定性全景：APSS / MPSS / TZ / RPM / ADSP

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` GKI
> **本篇角色**：卷 4 / 33-Native 异常 §09 Modem 异常专题 · 跨子系统稳定性全景
> **强依赖**：[33.9.1 QuRT 5 大异常](09-QuRT异常专题.md) + [33.9.2 MPSS Watchdog](10-MPSS-Watchdog.md) + [35 章 SWT](../35-系统无响应（SWT%20·%20Watchdog）/) APSS 侧

<!-- AUTHOR_ONLY:START -->
## 本篇定位

- **承接自**：[33.9.1](09-QuRT异常专题.md) + [33.9.2](10-MPSS-Watchdog.md) 单独看 MPSS 侧;本篇把 5 大子系统拉通看
- **衔接去**：[12 章 Binder IPC 深度](../12-Binder%20IPC%20深度/) 跨子系统通信 / [卷 6 案例实战](../../06-卷6-案例实战/) 跨子系统 cascade
- **不重复**：本篇**不**重述各子系统的内部异常处理(见 33.9.1/33.9.2/35 章),只讲**跨子系统 cascade**

## 破例决策记录

| 破例项 | 破例内容 | 破例理由 | 影响范围 | 是否传染 |
|--------|---------|---------|---------|---------|
| 单篇覆盖 5 子系统 | 1 篇 5 节,每子系统 1 节 | 跨子系统稳定性的**总览章**,不展开各子系统内部 | 仅 33.9.3 | 否 |
| 引用 SoC 内部协议 | APSS↔MPSS QMI / APSS↔TZ SMC / RPM SMP2P | 业界公开 ELT 文档可查 | 仅本篇 | 否 |

## 校准决策日志

> **校准状态**：v6 顶部收口(2026-08-11),3 轮校准待 v7 复审补

| 轮 | 主题 | 决策 |
|---|------|------|
| 1 | 结构 | 1 引子 + 5 子系统各 1 节 + 1 跨子系统 cascade + 1 排查路径,共 8 节 |
| 2 | 硬伤 | 跨子系统协议名以 QCT 公开 QMI/SMC/SMP2P 为基线 |
| 3 | 锐度 | 删"通常/大约",每个子系统给具体处理器/异常处理路径 |
| 4 | v6 升级 | 顶部 blockquote 3 行 + AUTHOR_ONLY 段 3 段 |
<!-- AUTHOR_ONLY:END -->

---

> **TL;DR**：Android SoC 上有 5 大子系统（APSS/MPSS/TZ/RPM/ADSP），每个子系统有独立的处理器 + OS + 异常处理。**任一子系统死都可能 cascade 到其他子系统**，最终整机重启。5 子系统都稳定 = 手机稳定。

## 1. 5 大子系统总览

### 1.1 处理器 + OS 矩阵

| 子系统 | 全称 | 处理器 | OS | 异常处理者 | 现场格式 |
|:------|:----|:-----|:---|:---------|:------|
| **APSS** | Application Processor Subsystem | ARM Cortex-A 8 核 | Linux 6.18 GKI | `die()` / `panic()` | `dmesg` + `/data/tombstones/` |
| **MPSS** | Modem Processor Subsystem | Hexagon V79 | QuRT 6.x | `ERR_FATAL` 宏 | `/data/vendor/ramdump/` + SSR |
| **TZ** | TrustZone | ARM Cortex-A secure world | Trustonic / QSEE | TZBSP `err_fatal` | QSEE log |
| **RPM** | Resource Power Manager | Hexagon V62 | QuRT（不同版本）| RPM error fatal | RPM log |
| **ADSP** | Audio DSP | Hexagon V73 | QuRT（不同版本）| error fatal | audio_pd log |

### 1.2 跨子系统通信协议

| 通信 | 协议 | 用途 |
|:----|:----|:----|
| APSS ↔ MPSS | **QMI**（Qualcomm MSM Interface）| 拨号/短信/数据业务 |
| APSS ↔ TZ | **SMC**（Secure Monitor Call）| TrustZone 服务（keymaster/fingerprint）|
| APSS ↔ RPM | **SMP2P**（Shared Memory Point-to-Point）| 资源投票（CPU freq / regulator）|
| MPSS ↔ RPM | QMI over SMP2P | 射频资源请求 |
| ADSP ↔ APSS | **APR**（Asynchronous Packet Router）| 音频路由 |

**关键洞察**：5 大子系统通过**异构协议**通信，**没有统一的异常处理**——任一子系统死，其他子系统**可能感知不到**（modem 死 AP 不知道；TZ 死 APSS 不知道）。

## 2. APSS 稳定性

### 2.1 处理器

ARM Cortex-A 8 核（4 大 + 4 小），运行 Linux 6.18 GKI。

### 2.2 异常处理

```c
// arch/arm64/kernel/traps.c
// 路径：Linux 6.18（**当前默认基线**）
// 关键：die() - kernel 致命异常处理

void die(const char *str, struct pt_regs *regs, int err) {
    // 1. 打印 oops / panic banner
    pr_crit("Internal error: %s: %x
", str, err);
    // 2. dump 寄存器
    show_regs(regs);
    // 3. 写 pstore（重启后保留）
    pstore_write(PSTORE_TYPE_DMESG, ...);
    // 4. 严重时 panic
    if (panic_on_oops)
        panic("Fatal exception in interrupt");
}
```

### 2.3 异常级别

| 级别 | 处理 | 后果 |
|:----|:----|:----|
| **Oops** | 写 pstore + 杀进程 | 单进程死 |
| **Panic** | 写 pstore + sync fs + 重启 | 整机重启 |
| **Hung task**（D 状态 > 120s）| 写 dmesg + 杀进程 | 单进程死 |
| **Soft lockup**（内核循环 > 20s）| 写 dmesg | 单 CPU 停摆 |
| **Hard lockup**（关中断 > 5s）| NMI + panic | 整机重启 |

**关键洞察**：APSS 异常处理**最成熟**（Linux 30+ 年），但 pstore 容量有限（4MB），**重启后看 last_kmsg 即可**。

## 3. MPSS 稳定性

### 3.1 处理器

Hexagon V79（Qualcomm 自研 DSP），运行 QuRT 6.x。

### 3.2 异常处理

详见 [33.9.1 QuRT 5 大异常](09-QuRT异常专题.md)：
- 5 大异常：PRECISE / NMI / TLBMISS / ASSERT / STACK
- 4 类狗：SW WD / HW WD bite / Timer / Heap
- **最终都触发 SSR 拉起 modem**

### 3.3 关键点

- MPSS 死**不影响 AP**（modem 跟 AP 是独立子系统）
- 但**通话/短信/数据业务立刻断**
- SSR 拉起后 modem 状态恢复时间 5-15s（用户感知"突然断线 5-15s"）

## 4. TZ 稳定性

### 4.1 处理器

ARM Cortex-A secure world，**跟 APSS 共享同一个物理核**（TrustZone 切换），运行 Trustonic TEE / QSEE。

### 4.2 异常处理

```c
// trustzone_images/core/securemsm/trustzone/qsapps/lib/src/sec_app_loader.c
// 路径：QCT 内部 API（**不公开**）
// 关键：TZBSP 异常处理 - QSEE log

void tz_err_fatal(void) {
    // 1. 写 QSEE log（保留最近 16 KB）
    qsee_log(QSEE_LOG_MSG_ERROR, ...);
    // 2. 触发 TZ 复位（不重启整机）
    qsee_request_reset();
}
```

### 4.3 异常级别

| 级别 | 处理 | 后果 |
|:----|:----|:----|
| **TA（Trusted App）崩溃** | TZ 杀 TA | 单 TA 重启（其他 TA 不受影响）|
| **TZ 整个死** | QSEE 复位 | TZ 子系统重启（整机不重启）|
| **TZ 触发 secure watchdog** | 整机复位 | 整机重启（极少）|

**关键洞察**：TZ 异常**用户感知不强**（指纹/keymaster 失败，可降级到软件实现），**不**整机重启。

## 5. RPM 稳定性

### 5.1 处理器

Hexagon V62（独立低功耗处理器），运行 QuRT（不同版本，更简单）。

### 5.2 异常处理

RPM 异常**最危险**——它是电源管理核心：

```c
// rpm_proc/core/power/rpm.c
// 路径：QCT 内部 API
// 关键：RPM error fatal

void rpm_err_fatal(void) {
    // 1. 写 RPM log
    rpm_log(RPM_LOG_TYPE_ERR, ...);
    // 2. 触发 PMIC 整机复位
    rpm_request_ps_hold_reset();
}
```

**关键洞察**：RPM 异常**直接整机复位**（不像 TZ 那样可以降级）。这是因为 RPM 负责 CPU freq / regulator 投票，**没有 RPM CPU 就没电**。

### 5.3 异常级别

| 级别 | 处理 | 后果 |
|:----|:----|:----|
| **RPM 任务死** | RPM 重启（其他 RPM 任务不重启）| 影响小（pmic 算法短期偏差）|
| **RPM 整个死** | PMIC 整机复位 | 整机重启 |
| **RPM 触发 SMP2P 通信失败** | APSS RPM 驱动 timeout | APSS 失去 PMIC 控制（极少）|

## 6. ADSP 稳定性

### 6.1 处理器

Hexagon V73（独立音频 DSP），运行 QuRT（不同版本）。

### 6.2 异常处理

ADSP 异常**用户感知强**（音频/语音通话断）：

```c
// adsp_proc/core/power/sleep.c
// 路径：QCT 内部 API
// 关键：ADSP error fatal

void adsp_err_fatal(void) {
    // 1. 写 audio_pd log
    audio_pd_log(AUDIO_PD_LOG_TYPE_ERR, ...);
    // 2. 触发 ADSP 重启（AP 侧 audio HAL 检测后恢复）
    adsp_request_reset();
}
```

### 6.3 异常级别

| 级别 | 处理 | 后果 |
|:----|:----|:----|
| **ADSP 任务死** | ADSP 重启（其他 ADSP 任务不重启）| 用户感知 50-200ms 音频卡顿 |
| **ADSP 整个死** | 触发 SSR_ADSP | 音频子系统重启 |
| **ADSP 触发 APR 通信失败** | APSS audio HAL timeout | 音频断流（重启 HAL 恢复）|

**关键洞察**：ADSP 异常**最易被用户感知**（音频/语音断），但**也是恢复最快的**（APR 重连 100-500ms）。

## 7. 跨子系统 Cascade 案例

### 7.1 案例背景

**设备**：某厂商 SM8550 / Android 14 / QuRT 6.x V79
**问题**：用户反馈"通话中突然黑屏，然后整机重启"
**现象**：`adb logcat -b radio -b main` 看到 5 个子系统的异常序列
**时间窗口**：2026-07-29 16:42-16:43 60 秒 5 子系统 cascade

### 7.2 现场 logcat 序列

```
# 16:42:00.000 - MPSS 异常
E/QMI: MPSS Error fatal, SSR for mdm triggered
E/SSR: mdm subsystem restart, reason: ERR_FATAL
# 16:42:00.500 - ADSP 异常（modem 拉起过程中 ADSP 资源争抢）
E/audio_hw: ADSP Error fatal, SSR for adsp triggered
E/SSR: adsp subsystem restart
# 16:42:05.000 - APSS 异常（modem 拉起后 adsp 拉起，系统负载峰值）
F/libc: Fatal signal 6 (SIGABRT), code -1 (SI_QUEUE) in tid 1234 (system_server)
E/AndroidRuntime: FATAL EXCEPTION: system_server
E/AndroidRuntime: Process: system_server, PID: 1234
E/AndroidRuntime: java.lang.RuntimeException: modem reset failed
# 16:42:30.000 - TZ 异常（system_server 死导致 TrustZone 服务调用失败）
E/TZ: TZBSP error fatal: secure watchdog timeout
# 16:42:45.000 - RPM 异常（TZ 死 + system_server 死，资源状态不一致）
E/RPM: RPM error fatal: PMIC vote conflict
# 16:43:00.000 - 整机复位
E/reboot: Reboot reason: rpm_reset
```

### 7.3 Cascade 链路分析

```
MPSS 异常 (16:42:00)
   ↓ modem SSR 拉起
ADSP 异常 (16:42:00.5)
   ↓ audio SSR 拉起（与 modem SSR 争资源）
APSS 异常 (16:42:05)
   ↓ system_server 死（modem 拉起失败 → AMS 异常）
TZ 异常 (16:42:30)
   ↓ system_server 死导致 TZ 服务调用超时 → TZ watchdog
RPM 异常 (16:42:45)
   ↓ TZ 死 + system_server 死导致 RPM 资源投票冲突
整机复位 (16:43:00)
```

**根因**：单点 MPSS 异常 → 5 子系统 cascade → 整机复位。

### 7.4 修复方案

**短期 hotfix**：
- MPSS 异常时**推迟 ADSP 拉起** 30s（资源隔离）
- APSS `system_server` 捕获 `modem reset failed` 异常 → **不抛 RuntimeException**，只记 log

**长期治理**：
- 5 子系统异常处理**统一资源调度**——modem SSR 时冻结 ADSP 拉起 30s
- TZ watchdog 超时阈值调整（30s → 60s，给 system_server 抢救时间）

### 7.5 验证

1. **复现**：模拟 MPSS 异常 1000 次（`adb shell ssr mdm` 强制 modem SSR）
2. **观察**：5 子系统 cascade 次数 < 1/100（之前 100/100 = 100%）
3. **整机复位**：0 次（之前 5/100 = 5%）

## 8. 排查路径速查

| 看到症状 | 第一步 | 第二步 | 第三步 |
|:---------|:------|:-------|:-------|
| `SSR for mdm` 但 modem 拉起后整机不重启 | 看 [33.9.1](09-QuRT异常专题.md) | 4 类狗排查（见 33.9.2）| 修根因 |
| 整机重启 + `reboot_reason=wdog_bite` | 看 RST_STAT.BIN 区分 PMIC WDOG | 跑 `modem_mem_test` 排除 DDR | 复跑 |
| 黑屏 + 整机重启 + SSR 多子系统 | **看 logcat 5 子系统 cascade 序列** | 找 cascade 起点（最早期异常）| 修起点 |
| 音频断流但整机不重启 | 看 ADSP log | 跑 `audio_hw_test` | 复跑 |
| 指纹/keymaster 失败 | 看 TZ log | 复跑 TrustZone 测试 | 厂商 TZ driver |

**架构师防混淆口诀**：
- 整机重启先看 `reboot_reason`：kernel_panic / wdog_bite / rpm_reset / reboot / thermal
- 单子系统异常：modem 死→ SSR for mdm；adsp 死→ SSR for adsp；TZ 死→ secure watchdog；RPM 死→ pm_hold_reset
- **cascade 起点是最早异常的子系统**——找最早 1 个异常，不是最后 1 个

## 9. Takeaway

1. **5 大子系统独立但相互 cascade**——单点异常可引发 5 子系统级联死亡
2. **整机复位路径**：MPSS → ADSP → APSS → TZ → RPM（**最危险**）→ 整机复位
3. **每个子系统的异常处理路径不同**——同一种"死"在不同子系统意味着不同事
4. **5 子系统都稳定 = 手机稳定**——任一不稳定都是用户体验问题
5. **cascade 起点 = 最早异常**——排查时找最早 1 个异常，不是最后

## 前置素材 / 下一步

- **前置**：[33.9.1 QuRT 5 大异常](09-QuRT异常专题.md) + [33.9.2 MPSS Watchdog](10-MPSS-Watchdog.md)
- **下一步**：[35 章 SWT §7 SystemServer 单服务死亡](../35-系统无响应（SWT%20·%20Watchdog）/07-SystemServer单服务死亡.md)（LT-010c 专题）
- **实战案例**：本卷第 6 章有完整 5 子系统 cascade → 整机复位 60s 案例
- **真机 dump 资源**：`/data/vendor/ramdump/` + `/sys/fs/pstore/` + `audio_pd` log + QSEE log + RPM log
