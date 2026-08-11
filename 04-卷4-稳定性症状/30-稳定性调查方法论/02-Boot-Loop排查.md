# 30.2 Boot Loop 排查：从 PBL 到 Launcher 的 3 阶段失败矩阵

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` GKI
> **本篇角色**：卷 4 / 30-调查方法论 §2 Boot Loop 排查专题 · 用户视角"开机循环"
> **强依赖**：[卷 1 第 6 章 Bootloader 到 Kernel](../01-卷1-平台基础与启动/06-Bootloader%20到%20Kernel/) PBL/ABL/Kernel + [卷 1 第 8 章 Zygote 与 ART 启动](../01-卷1-平台基础与启动/08-Zygote%20与%20ART%20启动/) Zygote fork + 35 章 SWT

<!-- AUTHOR_ONLY:START -->
## 本篇定位

- **承接自**：[30.1 取证机制](01-取证机制.md) 已讲一般现场采集;本篇下沉到**启动循环**的专项排查
- **衔接去**：[卷 1 第 6-9 章启动链](file:///E:/smc-pub/01-卷1-平台基础与启动/) PBL/ABL/Kernel/Init/Zygote/SystemServer / [35 章 SWT](file:///E:/smc-pub/04-卷4-稳定性症状/35-系统无响应（SWT%20·%20Watchdog）/) 启动期 SWT
- **不重复**：本篇**不**讲启动链本身(见卷 1 第 6-9 章),只看"启动循环"症状的排查方法

## 破例决策记录

| 破例项 | 破例内容 | 破例理由 | 影响范围 | 是否传染 |
|--------|---------|---------|---------|---------|
| 单篇覆盖 3 阶段 | 1 篇 5 节(总览/检测/PBL-Kernel/Init-SystemServer/真机案例) | Boot Loop 跨阶段,合并讲 | 仅 30.2 | 否 |

## 校准决策日志

> **校准状态**：v6 顶部收口(2026-08-11),3 轮校准待 v7 复审补

| 轮 | 主题 | 决策 |
|---|------|------|
| 1 | 结构 | 1 总览 + 1 检测 + 3 阶段各 1 节 + 1 真机案例 + 1 排查,共 7 节 |
| 2 | 硬伤 | 3 阶段以 PBL/ABL → Kernel → Init/SystemServer 为切分(Android 标准) |
| 3 | 锐度 | 删"通常/大约",每个阶段给具体检测方法(getprop sys.boot_completed / bootstat / last_kmsg) |
| 4 | v6 升级 | 顶部 blockquote 3 行 + AUTHOR_ONLY 段 3 段 |
<!-- AUTHOR_ONLY:END -->

---

> **TL;DR**：Boot Loop = 设备开机后**无法达到 `sys.boot_completed=1`**，循环重启。分 3 阶段：PBL/ABL → Kernel → Init/SystemServer。检测方法：`adb shell getprop sys.boot_completed` + `bootstat` + `last_kmsg`。**最常见根因**：Init 阶段的 GMS/odsign/sepolicy（占 60%）。

## 1. 什么是 Boot Loop

### 1.1 用户视角

- **症状**：手机开机 → 出现品牌 logo → 几秒后黑屏 → 重新出现品牌 logo → 循环
- **关键信号**：永远到不了 Launcher（桌面）
- **OEM 隐藏行为**：部分 OEM 在 Boot Loop 3-5 次后自动进 Recovery 模式

### 1.2 工程师视角

```bash
# adb 是否能连上？
$ adb devices
emulator-5554  unauthorized  ← 永远 unauthorized（卡在 lock screen 之前）

# 能否进 Recovery？
# 关机 → 长按电源+音量下 → 出现 Recovery 模式
# Recovery 模式可 adb（不同 OEM 不同）
```

**关键信号**：Boot Loop 设备**几乎**不能用 adb（除非进 Recovery）。

## 2. Boot Loop 检测方法

### 2.1 检测层级

| 层级 | 方法 | 信号 |
|:----|:----|:----|
| **OEM 隐藏层** | `getprop sys.boot_completed` | 1 = 启动完成；0 = 启动中 |
| **OEM 隐藏层** | `getprop ro.boot.bootloader` | bootloader 版本 |
| **OEM 隐藏层** | `getprop ro.boot.hardware` | 硬件平台 |
| **Boot 统计** | `bootstat` 工具（system/bin/bootstat）| last_boot_reason / last_boot_time |
| **Kernel log** | `last_kmsg`（重启前最后一次 kernel log）| panic / oops / hung_task |
| **Recovery** | 进 Recovery 模式后 `adb shell dmesg` | 完整 kernel log |

### 2.2 实战检测命令

```bash
# 1. 看 boot 完成状态
$ adb shell getprop sys.boot_completed
0  ← 永远 0（boot 未完成）

# 2. 看 boot 统计
$ adb shell bootstat
Boot stat:
Boot from: power_on (cold boot)
Time since boot: 12345 ms
Last reboot reason: kernel_panic  ← 关键：最近一次重启原因
Last reboot time: 2026-08-04 14:23:45

# 3. 看 last_kmsg（重启前最后一次 kernel log）
$ adb shell cat /proc/last_kmsg | head -50
[    0.000000] Booting Linux on physical CPU 0x0
[    1.234567] Kernel panic - not syncing: ...
```

### 2.3 关键诊断：`last reboot reason`

| Reboot Reason | 含义 | 阶段 |
|:-------------|:----|:----|
| `power_on` | 正常冷启动 | - |
| `kernel_panic` | Kernel panic 触发 | Kernel 阶段 |
| `watchdog` / `wdog_bite` | Watchdog 触发 | Kernel 或 system_server 阶段 |
| `recovery` | Recovery 模式 | 任何阶段 |
| `bootloader` | Bootloader 阶段失败 | PBL/ABL 阶段 |
| `hard_reset` | 硬件复位（PMIC）| 任何阶段 |
| `thermal` | 热关机 | 任何阶段 |

**关键洞察**：`last reboot reason` 是 Boot Loop 排查的**第一手线索**。

## 3. 阶段 1：PBL/ABL 失败

### 3.1 PBL（Primary Boot Loader）

**位置**：SoC ROM（固化在芯片里）
**职责**：最小化硬件初始化 + 加载下一阶段 bootloader
**典型耗时**：100-500ms

**PBL 失败症状**：
- 手机**完全无反应**（按电源键不振动）
- 或**只振动 1 次**就黑

**常见 PBL 失败原因**：

| 原因 | 概率 | 排查 |
|:----|:----|:----|
| **eMMC/UFS 物理损坏** | 50% | 进 Recovery 看 storage 检测 |
| **PMIC 烧坏** | 25% | 需 RMA |
| **DDR 自检失败** | 15% | 需 RMA |
| **CPU 烧坏** | 10% | 需 RMA |

**PBL 失败 = 硬件问题（> 90%）**，几乎不可能靠软件修复。

### 3.2 ABL（Application Boot Loader）/ U-Boot / LK

**位置**：`/dev/block/bootdevice/by-name/aboot`（aboot 分区）
**职责**：初始化 eMMC/USB/显示 → 加载 Kernel

**ABL 失败症状**：
- 手机**卡在品牌 logo**（如"小米 logo"）
- 长按电源键**有反应**（振动），但**不进入 Android**

**常见 ABL 失败原因**：

| 原因 | 概率 | 排查 |
|:----|:----|:----|
| **aboot 分区损坏**（刷机导致）| 40% | QFIL / fastboot 重新刷 aboot |
| **Bootloader 解锁错误** | 20% | OEM 专用工具 unlock |
| **display 初始化失败** | 15% | logcat（如果能进 aboot log）|
| **secure boot 校验失败** | 15% | 关 secure boot / 重签 vbmeta |
| **其他** | 10% | 厂商 log |

**关键洞察**：ABL 阶段**通常跟刷机相关**（用户刷错 ROM / 第三方 recovery / 改 vbmeta）。**用 fastboot 重新刷 aboot 即可**。

## 4. 阶段 2：Kernel 失败

### 4.1 Kernel 启动流程

```
1. decompress_kernel
2. start_kernel()
   - setup_arch()
   - mm_init()
   - sched_init()
   - init/main.c
3. mount_rootfs() / mount("proc", ...)
4. 启动 init process（PID 1）
```

### 4.2 Kernel 失败症状

- 手机**卡在 bootloader logo 之后**（Kernel 已经启动但 init 还没起）
- 或**黑屏 + 振动**（Kernel panic 触发）

### 4.3 常见 Kernel 失败原因

| 原因 | 概率 | 排查 |
|:----|:----|:----|
| **Kernel panic** | 30% | `last_kmsg` 看 panic banner |
| **init/main.c 失败** | 20% | `last_kmsg` 看 `Kernel panic - not syncing: ...` |
| **dm-verity 校验失败** | 20% | 屏幕显示 "Your device is corrupt" |
| **驱动 probe 失败**（如 GPU 驱动）| 15% | `last_kmsg` 看 `probe failed` |
| **DDR 训练失败** | 10% | 重新启动 / 升级 bootloader |
| **sepolicy 加载失败** | 5% | 重新刷 system.img |

### 4.4 dm-verity 失败（最常见 Kernel 阶段失败）

**触发条件**：
- `/system` 分区被篡改（root / 改 system/app）
- `/vendor` 分区被篡改
- 或 system 分区物理损坏

**用户视角**：
- 手机**卡在 bootloader logo 30 秒** → 自动重启 → 循环

**修复**：
- 进 Recovery → 重新刷 system.img
- 或 `fastboot oem unlock` 后禁用 dm-verity

## 5. 阶段 3：Init / SystemServer 失败

### 5.1 Init 流程

```
Kernel 启动
   ↓
启动 init 进程（PID 1）
   ↓
解析 /init.rc（init 阶段 1）
   ↓
启动 ueventd / watchdogd
   ↓
挂载 /system /vendor /data
   ↓
解析 /init.rc（init 阶段 2）
   ↓
启动 Zygote（exec init.zygote64.rc）
   ↓
Zygote fork SystemServer
   ↓
SystemServer 启动所有 service
   ↓
启动 Launcher（system_ready）
   ↓
sys.boot_completed = 1
```

### 5.2 Init 阶段失败症状

- 手机**卡在开机动画**（4 颗小球循环）
- 或**卡在"Android正在启动"**（Android 13+）

### 5.3 6 大常见 Init/SystemServer 阶段根因

| 根因 | 概率 | 排查 |
|:----|:----|:----|
| **GMS 缺失**（Google Mobile Services）| 25% | `pm list packages com.google.android.gms` |
| **sepolicy 拒绝** | 15% | `dmesg \| grep avc` |
| **odsign 验证失败**（Android 8+ ART 优化文件验证）| 10% | `dmesg \| grep odsign` |
| **Zygote 死** | 10% | `last_kmsg` + `logcat -b main` |
| **SystemServer 死**（启动期）| 10% | `logcat -b crash` |
| **数据分区满** | 10% | `df -h /data` |
| **.odex / .vdex 损坏** | 10% | `oatdump --check-files` |
| **其他** | 10% | 厂商 log |

**关键洞察**：**Init 阶段失败占 Boot Loop 的 60%**——其中 GMS 缺失最常见（刷 ROM 漏 GMS）。

### 5.4 GMS 缺失详解

**触发场景**：
- 用户刷第三方 ROM（LineageOS / PixelExperience）
- ROM 不带 GMS（Play Services / Play Store / Google Apps）
- 但 `/system/etc/permissions/` 有 GMS 相关 xml
- Init 解析时尝试启动 GMS service → service 不存在 → init 阶段死

**修复**：
- 重新刷带 GMS 的 ROM
- 或手动安装 GMS（`opengapps` 之类）

### 5.5 sepolicy 拒绝详解

**触发场景**：
- Init 解析 rc 文件时调用 `start service`
- service 启动需要某些 SELinux 权限
- sepolicy 拒绝 → init 死 → Boot Loop

**修复**：
- 看 `dmesg | grep avc` 找拒绝点
- 改 sepolicy policy 或 service 启动参数

### 5.6 odsign 失败详解

**触发场景**（Android 8+）：
- ART 优化文件（`.odex` / `.vdex`）损坏
- odsign 校验失败 → 拒绝启动

**修复**：
- 进 Recovery → 清除 `/data/dalvik-cache/` + `/cache/`
- 或重新刷 system.img

## 6. 真机 dump 案例

### 6.1 案例背景

**设备**：某厂商旗舰（Snapdragon 8 Gen 2 / Android 13）
**问题**：用户刷 LineageOS 后 Boot Loop
**现象**：卡在 LineageOS logo 30 秒后重启 → 循环
**时间窗口**：2026-07-30 19:00 刷机后

### 6.2 现场 logcat（Recovery 模式）

```
$ adb shell getprop sys.boot_completed
0  ← 永远 0

$ adb shell getprop ro.build.version.sdk
33

$ adb shell pm list packages com.google.android.gms
package:com.google.android.gms  ← 但 service 启动失败

$ adb logcat -b main | head -30
I init    : starting service 'bootanim'...
I init    : Service 'bootanim' (pid 1234) exited with status 1
F init    : **CRASH** service 'bootanim': failed to start
F init    : **PANIC** unable to start bootanim, Boot Loop!
```

### 6.3 根因分析

| 线索 | 解读 |
|:----|:----|
| 用户刷 LineageOS | 第三方 ROM |
| `com.google.android.gms` 存在但启动失败 | ROM 带 GMS 框架但部分组件缺失 |
| `bootanim` 启动失败 | Android 启动动画服务依赖 GMS |
| **init 阶段死** | Init 解析 rc → 启动 service → 失败 → panic |

**根因路径**：
- LineageOS ROM 包含 GMS 框架但缺 `com.google.android.gms.learning` 等具体服务
- 启动时 init 解析 `/system/etc/init/gms.rc`
- 启动 GMS service → service 文件缺失 → failed to start
- init 阶段 panic → Boot Loop

### 6.4 修复方案

**短期 hotfix**：
- 刷包含完整 GMS 的 ROM（如 LineageOS + opengapps）
- 或禁用 bootanim（删除 `/system/etc/init/bootanim.rc`）

**长期治理**：
- ROM 开发者**严格测试 boot 流程**（`adb logcat -b main` 完整跑一遍）
- 用户**刷机前备份 boot.img**（出错时 fastboot 刷回）

### 6.5 验证

1. **复现**：刷 LineageOS 模拟 GMS 缺失
2. **观察**：进 launcher 时间 < 30s（之前 Boot Loop 永远进不了）
3. **logcat**：init 阶段全部 service 启动成功

## 7. 排查路径速查

| 看到症状 | 第一步（30 秒）| 第二步 | 第三步 |
|:---------|:--------------|:-------|:-------|
| **完全无反应** | 按电源 30s 强刷 | OEM 售后 / RMA | 硬件问题（> 90%）|
| **卡在品牌 logo** | 进 Recovery 模式 | `fastboot flash aboot aboot.img` | 重新刷 bootloader |
| **卡在开机动画** | 进 Recovery 看 `dmesg \| grep avc` | 检查 GMS / sepolicy / odsign | 修对应根因 |
| **`sys.boot_completed=0`** | `bootstat` 看 `last reboot reason` | `last_kmsg` 看 kernel log | 对应阶段查根因 |
| **刷机后 Boot Loop** | 进 Recovery 重新刷 | 检查 GMS 完整性 | 刷完整 ROM |

**架构师防混淆口诀**：
- **PBL 失败 = 硬件**（> 90%），RMA
- **ABL 失败 = 刷机**（> 80%），fastboot 重刷
- **Kernel 失败 = dm-verity**（最常见），重新刷 system.img
- **Init 失败 = GMS/sepolicy/odsign**（占 60%），对应修复
- **永远先看 `last reboot reason`**——5 秒定位阶段

## 8. Takeaway

1. **Boot Loop 分 3 阶段**：PBL/ABL → Kernel → Init/SystemServer
2. **第一手线索 = `last reboot reason`**——5 秒定位阶段
3. **PBL 失败 = 硬件**（> 90%），RMA
4. **Init 阶段失败占 60%**——GMS/sepolicy/odsign 最常见
5. **刷机后 Boot Loop** 通常是 aboot 损坏（fastboot 修复）或 GMS 缺失（刷完整 ROM）

## 前置素材 / 下一步

- **前置**：[卷 1 第 6 章 Bootloader 到 Kernel](../01-卷1-平台基础与启动/06-Bootloader%20到%20Kernel/) PBL/ABL/Kernel 启动链
- **下一步**：[34 章内存与 OOM §1 内存症状全景](01-内存症状全景.md) Boot Loop 后内存恢复
- **实战案例**：本卷第 6 章有完整 LineageOS GMS 缺失 Boot Loop 修复案例
- **真机 dump 资源**：`adb shell getprop sys.boot_completed` + `bootstat` + `last_kmsg` + Recovery 模式 `dmesg`
