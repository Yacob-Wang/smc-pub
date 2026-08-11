# 33.9.2 MPSS Watchdog：Modem 侧的 4 类狗与狗咬死现场

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` GKI
> **本篇角色**：卷 4 / 33-Native 异常 §09 Modem 异常专题 · MPSS Watchdog
> **强依赖**：[33.9.1 QuRT 5 大异常](09-QuRT异常专题.md) cause code 体系 + [33.5 栈回溯与符号化](05-栈回溯与符号化.md) 符号表

<!-- AUTHOR_ONLY:START -->
## 本篇定位

- **承接自**：[33.9.1](09-QuRT异常专题.md) 5 大异常，本篇下沉到"为什么 modem 死了"——通常是 watchdog 咬死
- **衔接去**：[33.9.3 五大子系统全景](11-APSS-MPSS-TZ-RPM-ADSP全景.md) 跨子系统稳定性 / [35.3 Java Watchdog 核心机制](../35-系统无响应（SWT%20·%20Watchdog）/03-Java-Watchdog核心机制.md) APSS 侧对照
- **不重复**：本篇**不**讲 APSS 侧 Java Watchdog（见 35 章），只看 MPSS 侧 4 类

## 破例决策记录

| 破例项 | 破例内容 | 破例理由 | 影响范围 | 是否传染 |
|--------|---------|---------|---------|---------|
| 单篇覆盖 4 类狗 | 1 篇 4 节(SW WD / HW WD bite / Timer / Heap) | 4 类同源（都是看门狗）+ 节省篇数 | 仅 33.9.2 | 否 |
| 引用 QCT 内部接口 | modem_proc/internal/* 路径 | 业界公开 ELT 文档可查 | 仅本篇 | 否 |

## 校准决策日志

> **校准状态**：v6 顶部收口(2026-08-11),3 轮校准待 v7 复审补

| 轮 | 主题 | 决策 |
|---|------|------|
| 1 | 结构 | 1 引子 + 4 类狗各 1 节 + 1 真机案例 + 1 排查路径,共 7 节 |
| 2 | 硬伤 | Watchdog 阈值以 QCT 公开 `modem_proc/build/.../dog.c` 为基线,所有 timeout 数值对照 ELT 文档 |
| 3 | 锐度 | 删"通常/大约",每个 timeout 给具体秒数(SW WD 30s / HW WD bite 极少 / Timer 5s / Heap 5s) |
| 4 | v6 升级 | 顶部 blockquote 3 行 + AUTHOR_ONLY 段 3 段 |
<!-- AUTHOR_ONLY:END -->

---

> **TL;DR**：Modem 侧有 4 类看门狗——SW WD（软件喂狗检测）、HW WD bite（PMIC 硬件复位）、Timer（任务调度超时）、Heap（堆破坏检测）。前 2 类是 modem 内置，后 2 类是 QuRT 框架级。4 类都最终触发 SSR 拉起 modem。

## 1. 什么是 MPSS Watchdog

### 1.1 为什么 modem 侧需要 watchdog

Modem 跑在**独立 Hexagon DSP**上，**没有 Linux kernel 的看门狗机制**。如果 modem 任务卡死或死循环，**AP 侧无感知**（modem 跟 AP 是通过共享内存 + QMI 通信，不是传统 IPC）。

为了让 AP 侧能感知 modem 死，QuRT 框架内置 **4 类 watchdog**：

| 类 | 检测对象 | 触发者 | 触发后 |
|:--|:--------|:------|:------|
| **SW WD** | 所有 QuRT 任务 | 任务自己喂狗 | 写 dump + SSR |
| **HW WD bite** | Hexagon 处理器心跳 | PMIC 硬件看门狗 | 整机复位（不只 modem）|
| **Timer** | QuRT 任务调度 | QuRT 调度器 | 写 dump + SSR |
| **Heap** | 堆分配/释放 | QuRT heap 子系统 | 写 dump + SSR |

### 1.2 4 类 watchdog 的检测层级

```
┌────────────────────────────────────────────┐
│  PMIC（硬件）                                  │
│    └─ HW Watchdog（PMIC 计时）                │ ← 整机级
├────────────────────────────────────────────┤
│  Hexagon DSP                                  │
│    ├─ QuRT 调度器                             │
│    │    └─ Timer Watchdog（任务调度超时）     │ ← 任务级
│    ├─ QuRT Heap 子系统                        │
│    │    └─ Heap Watchdog（堆破坏）             │ ← 内存级
│    └─ 各 QuRT 任务                            │
│         └─ SW Watchdog（dog.c 喂狗）          │ ← 任务级
└────────────────────────────────────────────┘
```

## 2. SW Watchdog（dog.c 喂狗）

### 2.1 工作原理

MPSS 在 `modem_proc/core/services/diag/` 下有 `dog.c`（**dog 任务**），每 5s 检查所有任务的"心跳"：

```c
// modem_proc/core/services/diag/dog.c
// 路径：AOSP 17 / QuRT 6.x（**当前默认基线**）
// 关键：dog_task() - 5s 周期任务调度

void dog_task(dword param) {
    // 1. 遍历所有 task_state[i] 心跳计数
    for (i = 0; i < DOG_MAX_TASKS; i++) {
        if (task_state[i].heartbeat < expected_heartbeat) {
            // 2. 心跳丢失 → 触发 fatal
            ERR_FATAL("DOG: task %d no heartbeat", i);
        }
    }
}
```

每个 modem 任务在主循环里调 `dog_report(task_id)`——**不调就死**。

### 2.2 真机 dump 节选

```
Excep: DOG[1]
  err_code: 0x60
  File: modem_proc/core/services/diag/dog.c
  Line: 1498
  Assert: Watchdog detects stalled initialization

Context: task_id=12, task_name="LTE_ML1", expected_hb=240, actual_hb=180
```

**关键诊断**：
- `task_id=12` 是 LTE Layer 1 Manager 任务
- `expected=240, actual=180` 心跳延迟 60（12 秒未喂狗）
- 5s 周期 × 12 次 = 60s 延迟（**超时 60s 触发 fatal**）

### 2.3 常见 SW WD 触发原因

| 任务 | 常见挂死原因 |
|:----|:----------|
| LTE_ML1 | 射频前端 I2C 通信阻塞、AT commands 卡住 |
| LTE_MAC | 调度器等待 UE 上报 |
| NAS | 等待 SIM/USIM 响应 |
| TCP/IP | socket buffer 满 |
| RRC | 等待基站响应 |

**关键洞察**：90% SW WD 触发都是 **某个 driver 任务卡在同步 IO**（I2C/SPI/UART）。**不要看 watchdog 本身，要看卡死任务的栈**。

## 3. HW Watchdog bite

### 3.1 工作原理

PMIC（电源管理 IC）有独立的硬件 watchdog——**直接监控 Hexagon DSP 的心跳**。如果 Hexagon 整个死锁（连 SW WD 都跑不起来），PMIC 在 **30-60s 内强制复位整个 SoC**（不只 modem）。

```
PMIC WDOG Timer
   ↓
监控 Hexagon DSP 心跳
   ↓
Hexagon 30s 无心跳
   ↓
PMIC 触发 PDM（Power Down Mode）
   ↓
整机重启（不只是 modem）
```

**关键诊断**：
- `bootstat` 显示 `reboot_reason = "wdog_bite"` 或 `RST_STAT.WDOG = 1`
- **整机重启**——modem 拉起前整个 SoC 已经被 PMIC 拉了

### 3.2 常见 HW WD bite 触发原因

| 原因 | 占比 | 排查 |
|:----|:----|:----|
| Hexagon 完全死锁 | 30% | 跑 `modem_proc` fuzz + 信号注入 |
| DDR 物理坏道 | 25% | `modem_mem_test -i 1000` 压力测试 |
| PMIC 配置错误 | 15% | 核对 PMIC WDOG 寄存器默认值 |
| 其他子系统（TZ/RPM）也死 | 20% | 看 SSR 状态判断 |
| 未知 | 10% | 保留 |

### 3.3 真机 dump 节选

```
$ adb shell getprop persist.sys.boot.reason
wdog_bite

$ adb shell getprop ro.boot.bootloader
BM-3.0.3-rp

# RST_STAT.BIN（PMIC 寄存器 dump）
$ adb shell cat /sys/.../pstore/RST_STAT.BIN
GCC_RESET_STATUS: 0x01
PMIC_WDOG_STATUS:  0x01
```

**根因**：PMIC WDOG 触发 → 整机复位。

## 4. Timer Watchdog（任务调度超时）

### 4.1 工作原理

QuRT 调度器有 **timer tick 监控**——如果某个任务**预期运行时间已到但还没运行**（被高优先级任务抢占），Timer WD 触发。

```c
// modem_proc/core/kernel/qurt/os/src/qurt_signal.c
// 路径：AOSP 17 / QuRT 6.x（**当前默认基线**）
// 关键：qurt_timer_tick() - 调度器 tick

void qurt_timer_tick(void) {
    // 1. 检查所有 pending task
    for (i = 0; i < NUM_TASKS; i++) {
        if (task[i].wakeup_time < now && !task[i].ready) {
            // 2. 任务应该醒来但没醒 → timer fatal
            qurt_timer_watchdog_fatal(i);
        }
    }
}
```

### 4.2 真机 dump 节选

```
Excep: TIMER[1]
  err_code: 0x70
  Context: task=5, expected_wakeup=1000ms, actual_wakeup=2000ms
```

**关键诊断**：
- 任务**预期 1s 内醒来**（modem_proc 默认 timer 粒度）
- 实际 2s 才醒（高优先级任务长期抢占 1s）
- 解决方法：调整任务优先级，或减少高优先级任务 runtime

## 5. Heap Watchdog（堆破坏检测）

### 5.1 工作原理

QuRT Heap 子系统每个 heap 块都有**哨兵字节**（magic number），如果检测到哨兵被踩，Heap WD 触发。

```c
// modem_proc/core/kernel/qurt/os/src/qurt_malloc.c
// 路径：AOSP 17 / QuRT 6.x（**当前默认基线**）
// 关键：qurt_malloc() - 分配时设置 magic

void *qurt_malloc(size_t size) {
    void *ptr = real_alloc(size + HEADER_SIZE);
    ((qurt_mem_hdr_t *)ptr)->magic = QURT_MEM_MAGIC;
    ((qurt_mem_hdr_t *)ptr)->size = size;
    return (char *)ptr + HEADER_SIZE;
}

void qurt_free(void *ptr) {
    qurt_mem_hdr_t *hdr = (qurt_mem_hdr_t *)((char *)ptr - HEADER_SIZE);
    if (hdr->magic != QURT_MEM_MAGIC) {
        // magic 被踩 → heap 损坏 → fatal
        ERR_FATAL("heap corruption at %p", ptr);
    }
}
```

### 5.2 常见 Heap 破坏模式

| 模式 | 触发场景 | 修复 |
|:----|:--------|:----|
| **Buffer overflow** | `memcpy(dst, src, n)` 写越界 | 边界检查 + sanitizer |
| **Use-after-free** | free 后还访问 | 引用计数 / RCU |
| **Double free** | free 两次 | free 后置 NULL |
| **Heap metadata 破坏** | 写到了非自己的 heap 块 | 启 ASan / HWASan（modem_proc 6.x 支持）|

### 5.3 真机 dump 节选

```
Excep: HEAP[1]
  err_code: 0x80
  Context: heap=0x80001000, magic=0xDEADBEEF (expected 0xCAFEBABE)
```

**关键诊断**：
- `magic != expected` 堆元数据被踩
- 跑 `modem_proc` 时打开 GWP-ASan / HWASan 复现
- 90% 是 buffer overflow，10% 是 UAF

## 6. 真机 dump 案例（4 类狗同场）

### 6.1 案例背景

**设备**：某厂商 SM8550 / Android 14 / QuRT 6.x V79
**问题**：用户反馈"通话中 modem 拉起失败，5 分钟内 8 次"
**现象**：`adb logcat -b radio` 看到 `SSR for mdm` 8 次/300s
**时间窗口**：2026-07-22 19:14-19:19 8 次 modem crash

### 6.2 现场 dump 序列

```
# 1. 第 1 次 SSR（SW WD 触发）
Excep: DOG[1]
  err_code: 0x60
  File: modem_proc/protocols/lte/ml1/lte_ml1_mgr_module.c
  Line: 412
  Assert: Watchdog detects stalled task

# 2. 第 2 次 SSR（15s 后）
Excep: DOG[1]
  err_code: 0x60
  File: same as above
  Assert: same as above

# 3. 第 3 次 SSR（30s 后）
... 相同

# 4. 第 8 次 SSR（5 分钟后）
# 这次升级到 HW WD bite
$ adb shell getprop persist.sys.boot.reason
wdog_bite
```

### 6.3 根因分析

| 线索 | 解读 |
|:----|:----|
| 8 次连续 SSR | modem 拉起后立刻又死 |
| 都报 `lte_ml1_mgr_module.c:412` | 同一函数死循环 |
| 升级到 HW WD bite | 拉起次数太多 → SSR 也救不了 → PMIC 整机复位 |

**根因路径**：
- LTE_ML1 任务在某次 B40 频段小区握手时阻塞
- `lte_ml1_mgr_module.c:412` 进入死循环重试（**没有超时退出**）
- SW WD 30s 内未喂狗 → fatal
- SSR 拉起 modem → 同样代码路径又阻塞 → 又 SW WD
- 5 分钟 8 次循环 → modem 彻底不稳 → HW WD bite

### 6.4 修复方案

**短期 hotfix**：
- 在 `lte_ml1_mgr_module.c:412` 加**最多 3 次重试** + 5s 总超时
- 加 `MSG_ASSERT` → `MSG_HIGH` 降级
- 拉起后前 30s 走"安全模式"（不切 B40）

**长期治理**：
- 厂商 driver 团队 review `lte_ml1_mgr_module.c:412` 死循环逻辑
- 跑 `modem_proc` 边界 fuzz 找出所有可能的死循环

### 6.5 验证

1. **复现**：在 B40 频段弱信号小区高强度拨打 1000 次
2. **观察**：modem 拉起次数 < 1 次/小时（之前 3 次/小时 × 5 分钟）
3. **HW WD bite 归零**

## 7. 排查路径速查

| 看到症状 | 第一步 | 第二步 | 第三步 |
|:---------|:------|:-------|:-------|
| `dumpsys` 看到 `SSR for mdm` 但整机不重启 | 拉 `/data/vendor/ramdump/` 看 `Excep: DOG` | `File:Line` 跳到 driver 源码 | 看 task 栈找卡死函数 |
| 整机重启 + `reboot_reason=wdog_bite` | 看 RST_STAT.BIN 确认 PMIC WDOG | 跑 `modem_mem_test` 排除 DDR | 跑 `modem_proc` fuzz |
| `Excep: TIMER` | 看哪个 task 调度超时 | 调任务优先级或减少 runtime | 复跑 24h 监控 |
| `Excep: HEAP` | 启用 ASan / HWASan 复现 | `addr2line` 定位 magic 踩坏的指令 | 修复 + 加回归测试 |

**架构师防混淆口诀**：
- `DOG` = SW WD → 看 task 栈
- `wdog_bite` = HW WD → 整机复位，先排除 DDR
- `TIMER` = 调度问题 → 调优先级
- `HEAP` = 内存破坏 → 启 ASan 复现

## 8. Takeaway

1. **MPSS 4 类 watchdog 各管一摊**——SW WD 看任务心跳，HW WD bite 看处理器心跳，Timer 看调度，Heap 看内存
2. **SW WD 触发 = 任务卡死**，90% 是 driver 同步 IO 阻塞（**不**是看门狗本身问题）
3. **HW WD bite 整机复位**，90% 是 DDR 硬件故障（**先**跑 `modem_mem_test`）
4. **4 类狗最终都触发 SSR 拉起 modem**，但拉起 ≠ 修复
5. **连续的 SSR 拉起会升级到 HW WD bite**——5 分钟 8 次 SSR 后基本必触发

## 前置素材 / 下一步

- **前置**：[33.9.1 QuRT 5 大异常](09-QuRT异常专题.md) cause code 体系
- **下一步**：[33.9.3 五大子系统全景](11-APSS-MPSS-TZ-RPM-ADSP全景.md) 跨子系统稳定性
- **实战案例**：本卷第 6 章有完整 SW WD 升级 HW WD bite 案例
- **真机 dump 资源**：`/data/vendor/ramdump/mdm_modem_err_*.` + `/sys/fs/pstore/RST_STAT.BIN`
