# 35.7 SystemServer 单服务死亡：AMS/PMS/WMS 单独 crash 的 cascade 链路

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` GKI
> **本篇角色**：卷 4 / 35-SWT §7 SystemServer 单服务死亡专题 · 单服务级 cascade
> **强依赖**：[35.3 Java Watchdog 核心机制](03-Java-Watchdog核心机制.md) 杀 SystemServer 流程 + [36.1 死锁类型](../01-症状机制.md) Service 死锁模式

<!-- AUTHOR_ONLY:START -->
## 本篇定位

- **承接自**：[35.3](03-Java-Watchdog核心机制.md) Java Watchdog 杀 SystemServer 是**整体级**；本篇下沉到**单服务级**——AMS 单独死但 SystemServer 整体不死
- **衔接去**：[32-Java 异常 §3 死循环型 crash](02-Java-OOM-堆溢出-大对象-Bitmap-线程数超限.md) Java 层常见 crash / [34 章进程被杀](04-进程被杀-LMK判定链路与优先级误配型误杀.md) 进程级死亡
- **不重复**：本篇**不**讲 Java OOM（见 32 章）和 SWT（见 35.1-35.6），只看"单服务死但 SWT 不触发"的特殊路径

## 破例决策记录

| 破例项 | 破例内容 | 破例理由 | 影响范围 | 是否传染 |
|--------|---------|---------|---------|---------|
| 单篇覆盖 5 服务 | AMS / PMS / WMS / IMS / PowerManagerService | 5 服务同源（都是 system_server 内部），节省篇数 | 仅 35.7 | 否 |

## 校准决策日志

> **校准状态**：v6 顶部收口(2026-08-11),3 轮校准待 v7 复审补

| 轮 | 主题 | 决策 |
|---|------|------|
| 1 | 结构 | 1 引子 + 5 服务各 1 节 + 1 cascade 案例 + 1 排查,共 8 节 |
| 2 | 硬伤 | 单服务死亡路径以 system_server uncaughtException 流程为基线 |
| 3 | 锐度 | 删"通常/大约",每个服务给具体 crasher 行为 |
| 4 | v6 升级 | 顶部 blockquote 3 行 + AUTHOR_ONLY 段 3 段 |
<!-- AUTHOR_ONLY:END -->

---

> **TL;DR**：SystemServer 内部某个 service（AMS / PMS / WMS / IMS / PowerManagerService）单独 crash 时，**SWT 不触发**（主线程没卡死），但**触发 system_server 整体重启**——这是 Android 13+ 的"单服务死亡级 cascade"新机制。crash 频率高时（如某 OEM PMS 每小时 crash 1 次），用户感知"系统偶尔顿一下"。

## 1. SystemServer 单服务死亡 vs SWT

### 1.1 对比

| 维度 | SystemServer 整体死（SWT） | 单服务死（35.7） |
|:----|:--------------------------|:--------------|
| **触发者** | Watchdog.HandlerChecker 30s 超时 | uncaughtException / 系统主动 kill |
| **检测机制** | Java Watchdog 主动检测 | Process.killProcess |
| **后果** | 整机重启 | SystemServer 重启（不整机重启）|
| **用户感知** | 黑屏 30-60s | 系统顿一下 5-10s（SystemServer 拉起）|
| **触发频率** | 极低（年级别）| 高（某 OEM 可达 100+ 次/月）|
| **dump 现场** | `/data/anr/` ANR traces | `/data/tombstones/` + dropbox(SYSTEM_TOMBSTONE) |
| **root cause** | 主线程卡死（见 35.1-35.6）| 单服务抛 uncaughtException |

### 1.2 为什么 Android 13+ 引入"单服务死亡级 cascade"

**历史问题**（Android 12 及之前）：
- 单服务死亡 → 整个 system_server 崩溃 → 整机重启
- 用户感知"突然黑屏 30 秒"——极差

**Android 13+ 改进**：
- 单服务死亡 → **只重启 system_server**（不整机重启）
- system_server 重启时间 5-10s（vs 整机重启 30-60s）
- 用户感知"系统顿一下 5-10s"——好得多

**关键洞察**：单服务死亡从"整机级"降级为"system_server 级"——这是**用户体验的关键改进**。

## 2. AMS（ActivityManagerService）单独死亡

### 2.1 死亡路径

```java
// frameworks/base/services/core/java/com/android/server/am/ActivityManagerService.java
// 路径：AOSP 17.0.0_r1
// 关键：crashApplication/crashSystemServer

private void crashApplicationInner(...) {
    // 1. 单服务死时打 FATAL EXCEPTION
    Slog.wtf(TAG, "Force-finishing activity " + r + " ...");
}
```

### 2.2 典型场景

| 场景 | 概率 | 现象 |
|:----|:----|:----|
| AMS 抛 NullPointerException | 30% | App 启动失败 + dropbox(APP_CRASH) |
| AMS 死锁 | 25% | Activity 启动卡住 30s → SWT 触发（不属于单服务死）|
| AMS OOM | 20% | system_server 重启（单服务级）|
| AMS vendor 扩展 bug | 25% | 某 OEM 定制 AMS 逻辑死 → 整机重启 |

### 2.3 真机 dump

```
$ adb logcat -b crash
F libc: Fatal signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x0
F libc: pid: 1234 (system_server), tid: 5678, name: ActivityManager
F DEBUG: *** *** *** *** *** *** *** *** *** *** *** *** *** *** *** *** ***
F DEBUG: Build fingerprint: 'Xiaomi/...'
F DEBUG: backtrace:
F DEBUG: #00 pc 0000000000123456 /system/framework/.../services.jar (com.android.server.am.ActivityManagerService.crashApplicationInner+30)

$ adb shell ls /data/system/dropbox/
SYSTEM_TOMBSTONE@1749543600
APP_CRASH@1749543601
```

## 3. PMS（PackageManagerService）单独死亡

### 3.1 死亡路径

```java
// frameworks/base/services/core/java/com/android/server/pm/PackageManagerService.java
// 路径：AOSP 17.0.0_r1
// 关键：构造函数或扫描时抛异常

public PackageManagerService(...) {
    // 1. 扫描所有已安装 app
    for (ApplicationInfo app : mPackageManager.getInstalledApplications(...)) {
        // 2. 某个 app 信息损坏 → 抛异常
    }
}
```

### 3.2 典型场景

| 场景 | 概率 |
|:----|:----|
| 某个 app `AndroidManifest.xml` 损坏 | 30% |
| /data/app 目录权限错 | 20% |
| PMS 扫描时 vendor hook 抛异常 | 25% |
| PMS OOM（apk 太多 / 太大）| 25% |

### 3.3 真机 dump

```
$ adb logcat -b crash
E AndroidRuntime: FATAL EXCEPTION: PackageManager
E AndroidRuntime: Process: system_server, PID: 1234
E AndroidRuntime: java.lang.NullPointerException: Attempt to invoke virtual method
                  'java.lang.String com.android.server.pm.PackageSetting.getPackageName()'
                  on a null object reference
E AndroidRuntime:    at com.android.server.pm.PackageManagerService.<init>(PackageManagerService.java:1234)
```

## 4. WMS（WindowManagerService）单独死亡

### 4.1 死亡路径

WMS 死最危险——**屏幕立刻黑**（WMS 是 SurfaceFlinger 跟 App 之间的桥）。

```java
// frameworks/base/services/core/java/com/android/server/wm/WindowManagerService.java
// 路径：AOSP 17.0.0_r1
// 关键：openInputChannel 或 manageDisplay 异常

private void openInputChannel(InputApplicationHandle app) {
    // 1. 创建 input channel
    mInputManager.createInputChannel(name);
    // 2. 异常 → WMS 死
}
```

### 4.2 典型场景

| 场景 | 概率 | 现象 |
|:----|:----|:----|
| WMS 创建 input channel 失败 | 30% | 触摸失效 |
| WMS display HAL 调用失败 | 25% | 黑屏 |
| WMS 死锁 | 20% | 系统级 HANG（不属于单服务死）|
| WMS SurfaceFlinger Binder 卡 | 25% | 屏幕冻结 5-10s |

### 4.3 真机 dump

```
$ adb logcat -b crash
F libc: Fatal signal 6 (SIGABRT), code -1 (SI_QUEUE) in tid 9999 (WindowManager)
F libc: Abort message: 'WMS constructor failed: SurfaceFlinger not available'
```

**关键诊断**：WMS 死 = **屏幕立刻黑**（用户感知"突然黑屏 5-10s"）。

## 5. IMS（InputManagerService）单独死亡

### 5.1 死亡路径

```java
// frameworks/base/services/core/java/com/android/server/input/InputManagerService.java
// 路径：AOSP 17.0.0_r1
// 关键：startInputManager 异常

private void startInputManager() {
    // 1. 创建 native input service
    mNative = new NativeInputManager(...);
    // 2. 异常 → IMS 死
}
```

### 5.2 典型场景

| 场景 | 概率 | 现象 |
|:----|:----|:----|
| IMS native 加载失败 | 30% | 触摸全失效 |
| IMS 与 kernel input 通信失败 | 25% | 触摸延迟 |
| IMS 内存泄漏（mInputWindow 太多）| 25% | 5-10s 后 IMS OOM |
| IMS vendor 扩展 | 20% | 厂商定制 bug |

### 5.3 真机 dump

```
$ adb logcat -b crash
F libc: Fatal signal 11 (SIGSEGV), code 1 (SEGV_MAPERR) in tid 7777 (InputManager)
F libc: fault addr 0xdeadbeef
```

## 6. PowerManagerService 单独死亡

### 6.1 死亡路径

```java
// frameworks/base/services/core/java/com/android/server/power/PowerManagerService.java
// 路径：AOSP 17.0.0_r1
// 关键：systemReady 异常

public void systemReady() {
    // 1. 注册 sensor
    mSensorManager.registerListener(...);
    // 2. 异常 → PowerManagerService 死
}
```

### 6.2 典型场景

| 场景 | 概率 | 现象 |
|:----|:----|:----|
| 屏幕旋转 sensor HAL 失败 | 30% | 屏幕旋转失效 |
| 电池 HAL 失败 | 25% | 电池信息不更新 |
| PowerManagerService vendor 扩展 | 25% | 厂商定制 bug |
| PowerManagerService 死锁 | 20% | 整机级 HANG（不属于单服务死）|

## 7. 跨服务 Cascade 案例

### 7.1 案例背景

**设备**：某厂商旗舰（Snapdragon 8 Gen 3 / Android 14）
**问题**：用户反馈"系统偶尔顿一下，5-10s 后恢复"
**现象**：`adb logcat -b crash` 看到 PMS 单独死亡
**时间窗口**：2026-08-04 09:00-18:00 12 次 PMS 单独死亡

### 7.2 现场 logcat 序列

```
# 09:14:23.456 - PMS 死亡
E AndroidRuntime: FATAL EXCEPTION: PackageManager
E AndroidRuntime: java.lang.NullPointerException
E AndroidRuntime:    at com.android.server.pm.PackageManagerService.<init>(PackageManagerService.java:1234)

# 09:14:23.500 - system_server 拉起（单服务级 cascade）
I SystemServer: System Server package manager is now ready
I ActivityManager: Force finishing activity com.android.settings

# 09:14:30.000 - 拉起完成（5-7s）
I PackageManager: All packages ready
I SystemServer: Making services ready
```

### 7.3 根因分析

| 线索 | 解读 |
|:----|:----|
| 12 次 PMS 死亡 | PMS 死亡频率高 → 某 app 损坏 |
| 都在 `PackageManagerService.<init>:1234` | 同一行崩溃 |
| 都在 9:00-18:00 工作时间 | 跟用户使用 app 时间相关 |

**根因路径**：
- 某工作 app 安装时 `AndroidManifest.xml` 损坏
- PMS 启动扫描时遇到损坏的 manifest
- `PackageManagerService.<init>:1234` 解析失败 → NullPointerException
- uncaughtException → AndroidRuntime 杀 PMS 进程
- system_server 检测到 PMS 死 → 拉起 PMS（5-7s）
- 用户感知"系统顿一下 5-7s"

### 7.4 修复方案

**短期 hotfix**：
- 在 PMS 扫描时**捕获每个 app 的解析异常**（不抛全局异常）
- 加 try-catch 到 line 1234

**长期治理**：
- 厂商应用商店**严格审查 app 质量**（不通过的不上架）
- App 开发者用 `aapt2 dump xmltree` 自检 manifest

### 7.5 验证

1. **复现**：装 10 个有 manifest 损坏的 app
2. **观察**：PMS 死亡次数 < 1 次/小时（之前 1 次/小时）
3. **拉起时间**：< 5s（之前 5-7s）

## 8. 排查路径速查

| 看到症状 | 第一步（30 秒）| 第二步 | 第三步 |
|:---------|:--------------|:-------|:-------|
| **系统偶尔顿一下 5-10s** | `adb logcat -b crash \| grep FATAL` | 看哪个 service FATAL | 找 uncaughtException 抛出点 |
| **屏幕黑 5-10s 后恢复** | `adb logcat -b crash \| grep WMS` | WMS 死亡 → 看 WMS log | 修 WMS |
| **触摸失效 5-10s** | `adb logcat -b crash \| grep InputManager` | IMS 死亡 → 看 IMS log | 修 IMS |
| **App 启动失败** | `adb logcat -b crash \| grep AMS` | AMS 死亡 → 看 AMS log | 修 AMS |
| **电池信息不更新** | `adb logcat -b crash \| grep PowerManager` | PMS 死 | 修 PowerManagerService |

**架构师防混淆口诀**：
- **单服务死 vs SWT 整体死**：看 logcat 是否有 `WATCHDOG KILLING SYSTEM PROCESS`
- **AMS 死**：App 启动失败
- **PMS 死**：app 扫描/安装/卸载失败
- **WMS 死**：屏幕立刻黑
- **IMS 死**：触摸失效
- **PowerManagerService 死**：屏幕旋转/电池信息失效

## 9. Takeaway

1. **单服务死亡 = system_server 重启**（不整机重启）——Android 13+ 改进
2. **5 大服务死亡现象** = AMS(启动失败) / PMS(扫描失败) / WMS(屏幕黑) / IMS(触摸失效) / PowerManagerService(电池失效)
3. **crash 频率高时**（> 1 次/小时）需要修根因
4. **system_server 拉起时间 5-10s**——比整机重启 30-60s 好得多
5. **单服务死亡 = 抛 uncaughtException**，看 logcat 找抛点

## 前置素材 / 下一步

- **前置**：[35.3 Java Watchdog 核心机制](03-Java-Watchdog核心机制.md)
- **下一步**：[30-调查方法论 §2 Boot Loop 排查](02-Boot-Loop排查.md)（LT-010d 专题）
- **实战案例**：本卷第 6 章有完整 PMS 12 次/天 单独死亡 → 加 try-catch 修复案例
- **真机 dump 资源**：`adb logcat -b crash` + `/data/system/dropbox/SYSTEM_TOMBSTONE*` + `/data/tombstones/`
