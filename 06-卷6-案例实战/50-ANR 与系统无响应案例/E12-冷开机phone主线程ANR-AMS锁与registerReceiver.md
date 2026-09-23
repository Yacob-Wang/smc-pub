---
书卷: 卷 6　案例实战
章: 第 50 章　ANR 与系统无响应案例
节: E12 冷开机 phone 主线程 ANR：AMS 大锁与 registerReceiver
主旨: 按「时间线 → 主线程 20s 耗时分布 → 等 Binder 对端 → SS 侧 AMS 大锁（非 binder starve）→ 持锁排序 → 按包/pid 追 client → 优化」还原 OemBrand 冷开 com.android.phone ANR
目标读者: 稳定性 / Framework / 开机优化 oncall
前置章节: 卷4·第31章 ANR 深度；卷3·第24章 Perfetto
工程基线: AOSP 17.0.0_r1 + Linux android17-6.18 GKI；案例机 Android 16 OEM（OemBrand）+ AOSP 17 模拟器对照
源码定位:
  - frameworks/base/services/core/java/com/android/server/am/BroadcastController.java
  - frameworks/base/core/java/android/app/ContextImpl.java
  - packages/services/Telephony/src/com/android/phone/PhoneGlobals.java
验证方式: Perfetto（主线程 binder + thread_state + monitor contention + bindService/getCP 持锁排序 + caller/unbind 追 client + 估持锁 by 进程/目标）
状态: ✅ 完成
字数: 中文约 2500+（重写后按主线压缩表意）
---

# E12 冷开机 phone 主线程 ANR：AMS 大锁与 registerReceiver

## 一句话开场

冷开机 `com.android.phone` ANR 的主线只有一条：**Start proc → am_anr 这 ~22s，主线程大半时间在等同步 Binder；对端卡在 AMS 大锁；锁被 GMS/自研/settings 等 client 的 bindService·getContentProvider 拉长——不是 phone 自己算死，也不是 binder 线程 starve。**

现场常见两种错误写法：一是看到堆栈停在 registerReceiver，就认定电话进程「注册太多」；二是看到开机卡顿，就提议延后 SystemUI 或提前 phone。本文按同一条证据链往下推——每一步只回答一个问题，上一步的结论作为下一步的输入，避免结论跳步。每张表填完再往下翻，不要先跳到优化章节，否则又会变成没有证据链的经验贴空文，也难以交给下一任 oncall 复盘并且落地。

## 0. 调查主线（读本文的顺序）

```
① 时间线：Start proc → am_anr
② phone 主线程：这 20s 耗时分布在哪
③ 卡点性质：本地业务？网络？还是等 Binder 对端？
④ system_server：binder 线程 starve，还是 AMS 大锁？
⑤ 若是 AMS 大锁：危险窗长 API 墙钟排序，再拆等锁/持锁（§5c）
⑥ 追 client：按包名 / pid 划分「谁在制造锁紧张」；再按目标/caller 汇总估持锁份额（§5d）
⑦ 优化：先削制造锁的 client，再削 phone 暴露面
```

对照数据另见同目录分析过程中的 AOSP 17 模拟器冷启 Perfetto：用于证明「主线程大量 sync Binder」是基线现象，秒级等待才是 OEM 窗放大后的病变。

数据来源：Trace2 `OemBrand_CN6c_16_W_Perfetto_20260715160117.perfetto`（相对 trace 起点；SS `start_ts` 为空，非上电绝对 0 秒）。ANR 进程：`com.android.phone` **pid=4308**。

---

## 1. 时间线：Start proc → am_anr

| 相对 t | 事件 |
|:---|:---|
| 42.2s | `AMS_SYSTEM_READY` |
| **44.25s** | **`startPersistentApps`** |
| **44.26s** | **`Start proc: com.android.phone`（~19ms）** ← 调查起点 |
| 44.42s | `bindApplication` |
| 45.02s | `Start proc: gms.persistent` |
| 46.19s | 首次 `bindService:…ads.identifier`（短，**仍在解锁前**） |
| 50.9s | Launcher；Keyguard 仍 `isUnlocked: false` |
| **55–66s** | AMS 上长 bind / getCP **风暴窗** |
| 60.32s | phone 主线程单笔 binder **1168ms** |
| **62.89s** | **`finishUserUnlocked-0`** |
| **63.32s** | **`broadcastIntent … USER_UNLOCKED`** ← 真正解锁 |
| 65.78s | `AnrHelper#appNotResponding()`；dump 4308 |
| **66.61s** | **`am_anr:com.android.phone, pid:4308`** ← 调查终点 |

墙钟：**66.61 − 44.26 ≈ 22.4s**。  
`startPersistentApps` 在本 trace **早于** `USER_UNLOCKED`（解锁锚点 ~63s），属正常时序，不是「persist 起太早」单独致 ANR。

---

## 2. 这 20s：phone 主线程耗时分布在哪？

### 2.1 总账（pid 4308 主线程，44.26→66.61）

| 指标 | 数值 | 读法 |
|:---|:---|:---|
| 墙钟 | **~22350ms** | Start proc → am_anr |
| `binder transaction` 合计 | **17540ms** / 840 次 | 同步 Binder（含等回复） |
| 其中 ≥50ms | **12225ms** / 66 次 | 明显被对端拖长 |
| `thread_state=Running` | **1786ms** | 真正占 CPU |
| `thread_state=S` | **15066ms** | Sleep，主要在等 Binder |
| `R`/`R+` | ~5489ms | 可运行未持续占核 |

**结论**：约 **78%** 墙钟落在 sync Binder 切片上；CPU Running 仅约 **8%**。这不是「主线程忙了 20s」，而是 **大半时间在睡觉等对端**。

### 2.2 分阶段

| 阶段 | sync binder | ≥100ms 次数 | 画像 |
|:---|:---|:---|:---|
| 44–50s | 2517ms | 2 | 启动 + dex，binder 多但短 |
| 50–55s | 4164ms | 7 | 开始变长 |
| **55–66s** | **10858ms** | **24** | **风暴重叠，ANR 主因区** |

### 2.3 非 Binder 部分有多少？

主线程 ≥10ms 且非 `binder transaction` 的主要是：

- 启动壳：`ActivityThreadMain` ~108ms、`makeApplication` ~30ms  
- Dex/OAT：`mediatek-telephony-common` / `TranStk` / `gwsd` 等，单次几十 ms  
- 短 `checkService2` 等  

合计量级 **约 1–2s**，且集中在前几秒。  
按 Http/OkHttp/Socket/DNS 检索：**无秒级公网网络**堵主线程（偶发毫秒级多为 Radio 类名）。

**到这里可以收窄问题**：ANR 前的关键耗时 = **等同步 Binder 对端**，不是 phone 本地重业务/HTTP。

若有人坚持「还有隐藏的网络/数据库」，请其指出主线程上对应长 slice 名与时长；本份 Trace2 在主线程上给不出秒级候选。电话协议栈自身的 Radio「Network」类名不等于 HTTP 上网，不要混淆。

---

## 3. 等的是哪次 Binder？对端在干什么？

### 3.1 接口钉死

对主线程 ≥200ms 的 `binder transaction` 做 flow → system_server：

**几乎全部**是：

`AIDL::java::IActivityManager::registerReceiverWithFeature::server`

（偶发夹杂 `ITelephonyRegistry.listenWithEventList`，非主因。）

即 Java：`Context.registerReceiver*` → AMS `BroadcastController.registerReceiverWithFeatureTraced`。

### 3.2 决定性样本（最长一笔）

| 项 | 内容 |
|:---|:---|
| 时刻 | 60.316s |
| phone 主线程 | `binder transaction` **1168ms** |
| SS 线程 | `binder:1917_F` |
| 接口 | `registerReceiverWithFeature` |
| 注册方 | `MtkSuppServHelper$2` / `ACTION_SUPPLEMENTARY_SERVICE_UT_TEST` |
| contention | owner=`ActivityManager:procStart` @ `handleProcessStart`，`blocking from …registerReceiverWithFeatureTraced` |

**读法**：phone 已进入 AMS 注册路径，但 **拿不到 AMS 大锁**，在 monitor 上等待。

```java
// path: frameworks/base/core/java/android/app/ContextImpl.java
// commit: android-17.0.0_r1
// registerReceiver* → ActivityManager.getService().registerReceiverWithFeature(...)
// 调用线程同步等待回复

// path: frameworks/base/services/core/java/com/android/server/am/BroadcastController.java
// commit: android-17.0.0_r1
// registerReceiverWithFeatureTraced 需要 AMS 大锁；拿不到则 SS binder 线程阻塞 → 客户端主线程拉长
```

---

## 4. system_server：binder starve 还是 AMS 大锁？

### 4.1 判定

| 假说 | 证据 | 结论 |
|:---|:---|:---|
| binder 工作线程 starve（无线程干活） | 60–66s 多个 `binder:1917_*` 仍有 **Running**（单线程约 90–180ms 级），同时大量时间在跑 bind/getCP | **不支持 starve 为主因** |
| **AMS 大锁竞争** | 大量 `monitor contention … blocking from registerReceiverWithFeatureTraced`；owner 为 `bindServiceInstance` / `getContentProviderImpl` / `attachApplication` / `handleProcessStart` | **支持，主因** |

Binder PI 只能抬高处理线程调度优先级，**Java `synchronized`（AMS）无 PI**：phone 再急也只能等锁。

### 4.2 危险窗（55–67s）长 API 墙钟排序（先找风暴，再拆「等锁 vs 持锁」）

下面用 SS 上 `bindService:` / `getContentProvider:` / `startService:` / `attachApplication` / `Start proc:` 且 **dur≥100ms** 的 slice，按 **（线程, API）累计墙钟** 排序（并发可重叠，用于找谁最吃锁时间线）。

> **读表警告**：这里的 ms 是 **Binder/API 切片墙钟**，**不等于**持 AMS 时长。§5c 会证明：≥200ms 的这类切片里，约 **90%+ 时间是在 `monitor contention` 等 AMS**，真正持锁往往只有几十毫秒。表仍有用——它标出「谁在风暴里排队/干活」，定责看发起方（§5），持锁真相看 contention owner（§5c）。

| 排序 | SS 线程 | API | hits | 累计 ms | 峰值 ms |
|:---|:---|:---|:---|:---|:---|
| 1 | **android.fg** (2150) | bindService | 10 | **4444** | **1267** |
| 2 | binder:1917_2 | bindService | 5 | 2509 | 1222 |
| 3 | binder:1917_B | getContentProvider | 5 | 2289 | 1003 |
| 4 | binder:1917_13 | getContentProvider | 3 | 2012 | **1503** |
| 5 | binder:1917_14 | bindService | 4 | 1906 | 673 |
| 6 | system_server (1917) | bindService | 3 | 1810 | 690 |
| … | ActivityManager | Start proc / bind | — | 千毫秒级 | — |
| … | 多个 binder | attachApplication | — | 数百～八百 | — |

**单笔峰值 Top（看「最狠的一次」）**：

| hold_ms | SS 线程 | 在干什么 |
|:---|:---|:---|
| **1503** | binder:1917_13 | `getContentProvider: settings` |
| **1267** | android.fg | `bindService: …GoogleLocationManagerService` |
| **1222** | binder:1917_2 | `bindService: …PersistentDirectBootAwareApiService` |
| **1003** | binder:1917_B | `getContentProvider: oemassist.DeviceInfoProvider` |
| 900 / 882 / 825 | 多 binder | settings / oemai.bus getCP |
| 792 / 703 / … | 多 binder | AdServices / Chimera / AiAi / AdsId / phenotype… |

**到这里**：AMS 紧张 = 上述长切片所代表的 bind/getCP/attach **风暴**（大量线程挤在同一把锁上排队），不是「没 binder 线程」。  
峰值数字请先当「排队+干活」的墙钟；「是不是持锁 sleep」见 §5c。

---

## 5. 追 client：按包 / pid 划分「谁制造锁紧张」

持锁线程都在 **system_server (pid 1917)**。要问的是：**谁发起了这些 bind/getCP？**

### 5.1 本窗关键进程（Trace2）

| 包名 | 示例 pid | 角色 |
|:---|:---|:---|
| system_server | 1917 | 持锁执行方 |
| com.android.phone | **4308** | **受害者**（waiter），非持锁制造者 |
| com.google.android.gms.persistent | 4491 | GMS 常驻 |
| com.google.android.gms | 4890 | GMS |
| com.android.systemui | 4407 | 部分 Tile bind 贡献者 |
| com.android.settings | 5005 | settings 相关；同窗亦有 ANR |
| com.oem.core | 5343 | AdsId client（见 unbind） |
| tech.oemfind | 3978 | AdsId client |
| com.oem.care | 5595 | AdsId client |
| com.oemassist.mobile.service | 6123 | DeviceInfo / TPMS 目标侧 |
| com.oem.aiservice | 6031 | AiService 目标侧 |
| com.oem.brain | 5523 | 自研 Provider 相关 |

### 5.2 发起关系怎么读

| 持锁业务 | client 怎么定 | 本例证据 |
|:---|:---|:---|
| GMS Location 长 bind（android.fg） | 多为 **LocationManagerService** 代表位置请求去绑 GMS Provider；长 `startService … Location` 的 `caller=com.google.android.gms` | unbind 可见 `…Location… from system`；startService caller=gms |
| Chimera / AdsId Notification / NLP | **`caller=com.google.android.gms`** 占主导 | 多条 startService 明文 |
| AdsId `service.START` 连打 | 业务进程调 AdvertisingIdClient | unbind **from oemcore / oemfind / oemcare** |
| oemai / oemassist getCP·bind | 自研进程要 Provider/Service | 目标名即包；风暴窗 Start proc 可见 oemai/oemassist |
| settings getCP | 多客户端读 settings；峰值在 SS binder | 目标 `settings`；需结合各 App getCP（本例峰值 1503ms） |
| SystemUI | QS Tile / Quickstep 等 | unbind **from com.android.systemui**；早期 Wallpaper bind 仅 1–3ms |

### 5.3 制造锁紧张的优先级（定责用）

定责份额以 **§5d 估持锁 by 大类** 为准（墙钟风暴排序见 §4，机制见 §5c）：

| 优先级 | 谁 | 为什么 |
|:---|:---|:---|
| **P0** | **GMS**（含 Location / Chimera / AdsId 服务侧） | 估持锁约 **3.82s / 25%**；caller 明确 |
| **P0** | **传音 / Hoffnung / Palm 等 OEM**（oxygenbus、atomic*、aiservice…） | 估持锁约 **3.93s / 26%**，与 GMS **同级**——不是「只有 GMS」 |
| **P0** | **OomAdj + attachApplication**（进程启动附带） | 合计约 **3.76s**；叠在各 App Start 上，要靠削并发 bringUp |
| **P1** | **settings*** 首访 / getCP | 估持锁约 **0.78s**；墙钟很大但真持锁有限 |
| P2 | SystemUI | 估持锁可忽略；**延后整进程 SystemUI 不能治本** |
| — | **phone 4308** | **受害者**：主线程 sync `registerReceiver` 撞锁；**不在持锁榜** |

phone 的责任仅在 **暴露面**（主线程同步注册、MTK 把注册拖进风暴心），不在「持 AMS 锁」。

对外同步可用两句话：「锁是谁造的」看 §4–§5 / §5d；「phone 为什么中招」看 §2–§3。两张表不能并成一张，否则又会回到改 Telephony 却不动开机策略的老路。

---

### 5.4 用最长一笔把主线串起来（60.3s）

1. phone 主线程发起 registerReceiverWithFeature（MTK SuppServHelper）。
2. SS binder:1917_F 进入注册路径，申请 AMS 大锁。
3. 拿不到锁：owner 记为 ActivityManager:procStart（同时窗还有 Location/Chimera/oemai/settings 等 **秒级墙钟** 的 bind/getCP 切片——其中多数时间是别的线程在等锁或短持锁，见 §5c）。
4. phone 主线程 binder 切片拉到 **1168ms**（状态以 Sleep 为主）。
5. 之后 61–66s 仍连续多笔数百 ms 的同类等待，直到 AnrHelper / am_anr。

这说明：单笔 ANR 触发点是「注册广播等锁」，锁紧张的供给方是 **同窗一串 client 的 bind/getCP**，要用 §4 排序 + §5 client 表 + §5d 估持锁份额一起看，不能只盯 phone 堆栈。

### 5.5 和「延后 SystemUI」的关系（收口）

- 持锁线程：system_server，不是 SystemUI 线程。
- SystemUI 会贡献 QS Tile 等 bind（from com.android.systemui），属次要（估持锁可忽略，§5d）。
- 延后整个 SystemUI：伤体验，且消不掉 **GMS ≈ OEM** 双主力（各约四分之一持锁份额）。
- 若要动 SystemUI：只延后非关键 Tile/捕获类 bind（P2），不要动进程启动点。

## 5b. 补充：SystemUI 的 CPU 开销与「延后释出 CPU」假说

假说：延后 SystemUI → 释放 CPU → AMS 持锁线程分到更多算力 → 持锁变短 → phone 少等。  
用同一窗 **44.26→66.61s（墙钟 ~22350ms）**、**8 核** 的 	hread_state=Running（单位：核·毫秒，多线程可超过墙钟）验证。

### 5b.1 这段时间 CPU 负载什么样？

| 指标 | 数值 | 读法 |
|:---|:---|:---|
| CPU 数 | **8** | sched |
| 理论容量 | 22350×8 ≈ **178800** 核·ms | 墙钟×核数 |
| 全机 Running 合计 | **176829** 核·ms | ≈容量的 **99%** |
| 每秒全机 Running（44–66s） | 约 **7800–8000** ms/s | 8 核满转约 8000 → **持续近打满** |

结论：Start proc→am_anr 整段，机器几乎一直在高负载，不是「偶尔忙一下」。

按秒看 SystemUI vs system_server vs 全机（节选）：

| t_s | SystemUI run_ms | SS run_ms | 全机 run_ms |
|:---|:---|:---|:---|
| 50–53 | **851–1376**（SystemUI 峰） | 2500–3000 | ~7900 |
| 55–58 | 650–1030 | 1100–1570 | ~7900 |
| **60–66**（ANR 前） | **26–278**（已很低） | 1050–1400 | ~7900 |

**ANR 最危险的 60–66s，SystemUI CPU 已经不大**；更早的 50–53s 才是它的峰。

### 5b.2 SystemUI 能占多少？

| 范围 | SystemUI Running | 占全机 Running | 占 8 核容量 |
|:---|:---|:---|:---|
| 全窗 44.26–66.61 | **11479** 核·ms | 11479/176829 ≈ **6.5%** | ≈ **6.4%** |
| 风暴 55–67 | **4330** 核·ms | 低于 SS（15396）、且低于 overlaysuw（15817） | — |

同窗进程 Running 排序（节选）：**system_server ≈40s 核·ms** ≫ SystemUI ≈11.5s ≫ gms.persistent ≈4.5s ≈ phone ≈3.8s。  
风暴窗 Top 往往是 **overlaysuw / system_server / surfaceflinger**，SystemUI 只排后面。

### 5b.3 长切片线程缺的是 CPU 吗？

看两笔最长 AMS 相关 **API 墙钟**期间，线程自己的状态：

| API 墙钟切片 | 线程 | 期间 Running | Sleep(S) | Runnable(R/R+) | 其中等 AMS |
|:---|:---|:---|:---|:---|:---|
| Location bind **1267ms** | android.fg | **8ms** | **1211ms** | ~46ms | **1207ms** contention |
| Chimera bind **1222ms** | binder:1917_2 | **4ms** | **1179ms** | ~57ms | **1122ms** contention |

线程几乎在 **Sleep**，而且 Sleep 的主因是 **等 AMS 锁（monitor contention）**，不是 Runnable 饿 CPU，更不是「持着锁在睡觉偷懒」。扣掉等锁后，这两笔真正在锁内干活大约只剩 **~60ms / ~100ms 量级**（§5c）。

因此：就算把 SystemUI 的 ~6% CPU 全让出来，也**解释不了**这两笔 1.2s 级墙钟——它们根本没在跑满 CPU，甚至大部分时间都还没拿到锁。

### 5b.4 假说是否说得通？

| 说法 | 判定 |
|:---|:---|
| SystemUI 占了不少 CPU | **有限成立**：全窗约 **6.5%** 全机 Running；峰在 50–53s |
| 延后 SystemUI 能降低整机负载 | 早期有一点；**ANR 窗 60–66s SystemUI 已很轻** |
| 释出 CPU → 长切片更快做完 → 锁短 | **本例说不通**：长切片线程在 Sleep **等锁**，瓶颈不在 CPU 配额 |
| 延后 SystemUI 作为 phone ANR 主方案 | **仍不成立**（与 §5 client 定责一致） |

可讨论的边角：若未来 trace 显示 holder 大量 R+ 且 SystemUI 同秒打满多核，才值得评估「抢调度」；**本 Trace2 不是该画像**。

## 5c. 真正持 AMS 大锁时，时间花在哪？

§4 的秒级 `bindService`/`getContentProvider` **大半是等锁墙钟**（切片内 `monitor contention` 常占 90%+）。本节只回答：**已经拿到 AMS 之后，持锁这段为什么耗时。**

口径：对 55–67s SS 上相关 API，用切片内最长一笔 `monitor/Lock contention` 近似「等锁」，**墙钟 − 等锁 ≈ 真持锁**；再看真持锁段里的 `realStartServiceLocked` / `binder transaction` / `updateOomAdj_*` / 嵌套锁。

### 5c.1 量级：真持锁通常是几十～两百 ms，不是秒级

按 API 族汇总（真持锁 ≥50ms 的笔数）：

| API 族 | 真持锁≥50ms 笔数 | 真持锁合计 | 平均真持锁 | 持锁段常见构成 |
|:---|:---|:---|:---|:---|
| bindService（扣等锁后） | 22 | ~1800ms | ~81ms | `realStart` + 短 binder |
| attachApplication | 11 | ~1100ms | ~99ms | `updateOomAdj_processBegin` 等 |
| getContentProvider | 11 | ~900ms | ~82ms | 锁内装/查 Provider；长 binder 少 |
| finishAttachApplication | 5 | ~660ms | ~131ms | **串行 realStart 一串 Service** |
| startService | 6 | ~600ms | ~99ms | 常含 realStart |
| realStartServiceLocked | 4 | ~400ms | ~100ms | 单服务拉起（最「干净」的持锁干活） |
| publishService | 2 | ~150ms | ~74ms | 可卡在 **非 AMS 锁**（见下） |
| publishContentProviders | **0** | 0 | — | 本例墙钟几乎全是等别的 AMS owner |

读法：风暴里「秒级」是 **排队**；真正把锁占住的单段，本例多数落在 **80–150ms**，少数 finishAttach/getCP 到 **200–250ms**。

### 5c.2 持锁耗时的具体机制（按证据强度）

**① 持锁串行 `realStartServiceLocked`（最硬的「锁内干活」）**

`finishAttachApplication` 例（binder:1917_9，墙钟 280ms，等锁仅 28ms，**真持锁 ~252ms**）：

| 锁内切片 | ms | 含义 |
|:---|:---|:---|
| realStart CacheQuotaServiceImpl | 60 | ext.services |
| realStart Notification Assistant | **102** | 同上 |
| realStart Autofill InlineSuggestion | 16 | 同上 |
| realStart ExplicitHealthCheck | 27 | 同上 |
| 穿插 `updateOomAdj_startService` + `binder transaction` | 数十 | 调 oom 与短 IPC |

→ **持 AMS 把进程 attach 后的默认服务一家家拉起来**。线程这段以干活为主（Sleep 仅 ~46ms），不是空转。

单笔 `realStartServiceLocked` 也干净：GcmService **129ms**、Notification Assistant **102ms**、NetworkLocation **81ms**——切片内几乎无 monitor contention，就是锁内起服务。

**② bind / startService：拿到锁之后仍要起服务**

扣掉等锁后，真持锁常见 **~80–120ms**，嵌套仍是 `realStartServiceLocked` + 短 `binder transaction`。  
例：Location `NetworkLocationService` 墙钟 523ms，等锁 402ms，真持锁 ~121ms（含 realStart ~81ms）。  
AthenaTrackService 墙钟 401ms，其中 **308ms 在等 `ActivityManager.startProcess`**（还没拿到锁或在等起进程相关路径）；真正 `realStart` 只有 ~40ms。

**③ getContentProvider：真持锁短，锁内少见秒级 binder**

扣等锁后真持锁多在 **50–180ms**。oemai.bus 例：墙钟 882ms，等 broadcastIntent owner **649ms**，真持锁 ~233ms——其中可见短 binder ~15ms，以及再撞 **WMS InputMonitor** 嵌套锁 ~48ms；**没有**「持 AMS 睡等 App 秒级 HTTP」这种切片。  
settings / oemassist 等长 getCP 墙钟，拆完后真持锁往往只剩 **~50–80ms**。

**④ publishService：锁内可被非 AMS 锁拖住**

例：publishService 墙钟 199ms、几乎无 AMS contention，但 **190ms 在等 `InternTable` lock**（另有短 thread list lock）。  
→ 栈上像在 publish，实际 Sleep 是因为 **ART/运行时锁**，仍会让别人等 AMS（若此时仍持 AMS）或拉长 publish 路径。

**⑤ publishContentProviders：本例几乎不是「长持锁」**

例：publishContentProviders(gms.auth.accounts) 墙钟 **662ms**，其中 **638ms** 是 `monitor contention` 等另一个线程的 `attachApplication`。  
→ 看起来像在 publish Provider，其实在 **排队等 AMS**。

**⑥ StorageManager 特例（别人等它 bind 时）**

`SMS.mount` 外层有 **数秒** vold/fuse binder；其中 `bindService ExternalStorageServiceImpl` 墙钟 436ms，等 publishService owner ~302ms 后，真持锁约 **~134ms**。  
→ 存储挂载链路上的 media fuse bind 会短暂占 AMS；外层秒级主要是 **vold**，不要整段都算进 AMS 持锁。

### 5c.3 真持锁时线程为什么还是 Sleep 多？

对「真持锁 ≥50ms」样本：平均 Running 往往只有 **个位数～十几 ms**，Sleep 仍可达数百（因为墙钟里还叠着等锁段）。**纯持锁干活**的样本（如 finishAttach 252ms、realStart 129ms）Running/有效干活占比才明显上去。

持锁段 Sleep 的来源（本例）：

1. **锁内短 binder**（schedule 服务/进程）——单笔通常远小于外层等锁；  
2. **嵌套非 AMS 锁**（InternTable、thread list、WMS InputMonitor、PMS snapshot、PowerManager…）；  
3. **锁内同步起服务路径**本身含阻塞点（realStart 里也会有短 binder）。

不是「拿了锁故意不跑」；是 **锁保护的临界区里包含阻塞式子操作**。

### 5c.4 一句话收口

| 问题 | 答案 |
|:---|:---|
| 真持锁为何耗时？ | 本例主要是 **`realStartServiceLocked` / finishAttach 串行起服务 + updateOomAdj + 短 binder**；其次 getCP 锁内装查；再次嵌套非 AMS 锁（InternTable 等）。 |
| 有没有「持锁 sleep 空等」？ | 有阻塞，但是 **等下游/嵌套锁/短 IPC**，不是空转；秒级墙钟仍主要来自 **等 AMS 排队**。 |
| 优化砍哪里？ | 减少风暴窗 **同时 bringUp 的服务/Provider 数量与并发**（少 finishAttach/realStart/getCP 持锁），并削 client 制造的排队；不是去「叫醒」某个 Sleep 中的 holder。 |

## 5d. 按进程/目标的估持锁分布（谁占了锁）

§5c 回答「持锁时在干什么」；本节回答「**这些持锁毫秒按目标/caller 摊到谁头上**」。  
完整交互图见 Canvas：`tecno-ams-hold-by-process.canvas.tsx`（Cursor canvases；同源明细见同章 [`_assets/ams_hold_by_proc_result.txt`](_assets/ams_hold_by_proc_result.txt)）。

**窗口**：`Start proc: com.android.phone` → `am_anr`（**22351ms**）。  
**口径**：AMS 大锁物理上只在 **system_server** 线程上持有；表中「进程」= 该次持锁所服务的**目标/调用方**（bind/start/getCP/Start proc 名，或 startService 的 caller）。估持锁 = API 切片墙钟 − 同线程嵌套的 `monitor contention`。线程·ms 可并发叠加；区间合并后才是 AMS 忙墙钟。

### 5d.1 大类分布

| 大类 | 估持锁 | 占比 |
|:---|:---|:---|
| GMS（含 Location） | **3.82s** | 25% |
| 传音 / Hoffnung / Palm 等 OEM | **3.93s** | 26% |
| OomAdj | 1.94s | 13% |
| attachApplication（未拆包） | 1.82s | 12% |
| 其他 Google | 1.49s | 10% |
| AOSP / android.* | 1.34s | 9% |
| settings* | 0.78s | 5% |

**合计**：线程·ms **15.2s**；区间合并后 AMS 约忙 **11.0s** 墙钟。

### 5d.2 Top 细项（估持锁）

| 排序 | bucket（归因目标/caller） | 估持锁 | hits | 读法 |
|:---|:---|:---|:---|:---|
| 1 | `com.google.android.gms*` | **3.03s** | 138 | GMS 服务侧主力 |
| 2 | `system_server (OomAdj)` | **1.94s** | 292 | 启动附带路径 |
| 3 | `attachApplication`（目标 App，未拆包） | **1.82s** | 38 | 进程 attach 串行 |
| 4 | `com.google.android.gms (Location)` | **0.66s** | 19 | 另计入 GMS 大类 |
| 5 | `com.transsion.kolun.oxygenbus2.serviceBinder` | **0.60s** | 39 | OEM 总线 |
| 6 | `settings (ContentProvider)` | **0.59s** | 35 | 墙钟大、真持锁有限 |

其后较显眼：`com.google.android.as` ~0.45s、`Hoffnung RemoteConfigProvider` ~0.26s、`atomicbrain` / `aivoiceassistant` / `palm.find` 等百毫秒级。

### 5d.3 读表要点

1. **GMS\* ≈ 3.03s**（加 Location 共约 **3.82s / 25%**）；合并墙钟约 2.8～3.5s。  
2. **传音 oxygenbus / atomic\* / Hoffnung / Palm** 与 GMS **同级**，合计约 **3.9s / 26%**——定责不能写成「只有 GMS」。  
3. **OomAdj + attachApplication** 约 3.8s，属进程启动附带的系统路径（会叠在各 App Start 上）。  
4. **`com.android.phone` 不在持锁榜**——ANR 窗内它是等锁方（`registerReceiver`），不是持锁制造者（明细里 phone 估持锁仅约 31ms / 0.2%）。  
5. settings getCP **墙钟**很大，但真持锁合计仅约 **0.59s**（多数时间在排队等锁）。

→ 与 §5.3 定责一致：削锁要 **GMS 与 OEM 双线并行**，并压 attach/OomAdj 并发；phone 只收暴露面。

### 5d.4 脚本完整输出

同源文件：[`_assets/ams_hold_by_proc_result.txt`](_assets/ams_hold_by_proc_result.txt)（`ams_hold_by_proc.py`，窗 = Start proc phone → am_anr）。下面是全文，便于对照复算、不依赖本机 `E:\emulate\traces`。

```text
Window: phone Start -> am_anr
t0=132650253853 t1=155001257239 win_ms=22351.0
API rows=1147 hold_events=879
TOTAL est_hold thread-ms=15236.5
TOTAL est_hold merged wall-ms=11014.2
GMS* rollup thread-ms=3817.1 merged-wall-ms=3468.9

=== By process/bucket (est AMS hold) ===
bucket                                                   hits    hold_ms  merged_ms    wall_ms  max_hold    pct
com.google.android.gms*                                   138     3032.7     2776.4    20717.9     170.9  19.9%
system_server (OomAdj)                                    292     1938.7     1938.7     2134.1      94.4  12.7%
attachApplication (target app)                             38     1818.9     1811.6     6355.8     265.8  11.9%
com.google.android.gms (Location)                          19      660.8      660.8     4595.6     121.6   4.3%
com.transsion.kolun.oxygenbus2.serviceBinder               39      596.5      585.9     5718.2     184.1   3.9%
settings (ContentProvider)                                 35      593.8      593.8     6634.7      65.6   3.9%
com.google.android.as                                       4      453.3      453.3     2110.3     300.0   3.0%
com.hoffnung.cloudControl.RemoteConfigProvider             23      256.6      256.6     2194.6      76.4   1.7%
com.android.printspooler                                    2      246.2      246.2      642.8     142.2   1.6%
com.transsion.atomicbrain                                   1      232.9      232.9      232.9     232.9   1.5%
com.transsion.aivoiceassistant:voiceinteractionservice      1      217.0      217.0      217.0     217.0   1.4%
com.google.android.providers.media.module                   3      196.7      196.7      830.2     106.8   1.3%
tech.palm.find:remote                                       1      168.4      168.4      168.4     168.4   1.1%
com.google.android.ext.services                             4      142.1      142.1      151.7      86.1   0.9%
com.hoffnung.mobile.service                                 1      135.4      135.4      135.4     135.4   0.9%
com.transsion.microintelligence                             2      133.9      133.9      187.1     115.0   0.9%
com.transsion.launcher3                                     1      133.8      133.8      135.3     133.8   0.9%
com.transsion.thunderback                                   1      125.8      125.8      125.8     125.8   0.8%
tech.palm.find                                              2      114.7      114.7      423.6      92.6   0.8%
com.transsion.tranradionet                                  3      110.5      110.5      290.5      54.1   0.7%
android.process.media                                       1      106.3      106.3      106.3     106.3   0.7%
com.transsion.keyguardgesture                               1      106.0      106.0      106.0     106.0   0.7%
android.intent.action.ACTION_PREFERRED_ACTIVITY_CHANGED    42      103.9      103.9      187.7      21.6   0.7%
com.android.nfc                                             1      102.0      102.0      102.0     102.0   0.7%
com.transsion.thunderback.notipkgprovider                   2      101.5      101.5      211.3      96.1   0.7%
android.telephony.CellBroadcastService                      6      101.0      101.0      389.2      57.9   0.7%
com.transsion.trancare                                      3       98.3       98.3      560.4      81.4   0.6%
com.google.android.inputmethod.latin                        2       92.8       83.9       92.8      53.5   0.6%
com.transsion.kolun.aiservice                               2       90.2       90.2      756.6      57.1   0.6%
com.transsion.atomiccore.coreprovider                       2       90.1       90.1      198.5      81.9   0.6%
com.android.settings                                        2       88.9       88.9      104.5      67.6   0.6%
provider:tech.palm.find.common.SwitchProvider               1       84.9       84.9      469.0      84.9   0.6%
android.intent.action.BATTERY_CHANGED                      14       83.6       83.6      116.1      45.9   0.5%
com.android.localtransport                                  2       82.7       82.7      403.7      64.3   0.5%
com.google.android.apps.wellbeing                           2       81.0       81.0      306.8      62.7   0.5%
com.google.android.gms                                      1       78.9       78.9       78.9      78.9   0.5%
com.google.android.mobstore.service.START                   1       77.7       77.7      406.4      77.7   0.5%
com.google.settings                                         2       76.8       76.8      467.7      41.5   0.5%
com.transsion.ThemeProvider                                 2       76.4       76.4      910.1      65.0   0.5%
com.transsion.multiwindow                                   2       74.1       74.1      122.1      64.5   0.5%
com.android.cellbroadcastreceiver                           1       62.7       62.7       62.7      62.7   0.4%
com.google.android.contextmanager.service.ContextManagerService.START     1       62.3       62.3      270.2      62.3   0.4%
provider:cellbroadcast                                      1       60.4       60.4       70.6      60.4   0.4%
com.transsion.atomiccore                                    1       57.5       57.5       57.5      57.5   0.4%
android.intent.action.MEDIA_RESOURCE_GRANTED               13       56.9       56.9       56.9      11.2   0.4%
com.google.android.c2dm.intent.REGISTER                     1       56.9       56.9      210.7      56.9   0.4%
com.google.android.cellbroadcastreceiver                    1       55.5       55.5       55.5      55.5   0.4%
android.intent.action.QUICKSTEP_SERVICE                     2       54.1       54.1       61.7      42.1   0.4%
tech.palm.find.action.HEADSET_LOCATION                      1       53.9       53.9       58.8      53.9   0.4%
com.transsion.dataservice.provider                          1       51.8       51.8      354.5      51.8   0.3%
com.transsion.applock.provider                              3       51.1       51.1      222.3      33.9   0.3%
com.hoffnung.DeviceInfoProvider                             1       50.2       50.2     1003.1      50.2   0.3%
com.transsion.applock                                       1       49.3       49.3       49.3      49.3   0.3%
com.google.android.cellbroadcastreceiver → com.google.android.cellbroadcastreceiver     1       45.6       45.6       62.0      45.6   0.3%
com.transsion.overlaysuw                                    1       44.7       44.7       44.7      44.7   0.3%
com.google.android.gms.persistent                           1       44.7       44.7       44.7      44.7   0.3%
com.transsion.tranradionet → com.transsion.tranradionet     3       43.7       43.7      194.8      15.6   0.3%
com.google.android.gsf.gservices                            7       42.8       42.8      484.6      24.4   0.3%
com.hoffnung.DeviceInfoProvider2                            2       42.7       42.7      550.5      24.1   0.3%
com.transsion.systemserver                                  1       40.2       40.2       40.2      40.2   0.3%
provider:media_legacy                                       1       39.9       39.9      305.2      39.9   0.3%
com.transsion.atomicbrain.firebaseinitprovider              1       39.6       39.6       39.6      39.6   0.3%
com.hoffnung                                                2       38.9       38.9     1054.5      31.3   0.3%
com.android.systemui                                        4       36.2       36.2       36.4      30.2   0.2%
com.transsion.atomiccore.androidx-startup                   1       36.1       36.1       66.1      36.1   0.2%
com.google.android.adservices.api                           2       35.2       35.2     1465.9      20.6   0.2%
android.telephony.data.DataService                          3       34.5       34.5       70.6      20.9   0.2%
com.transsion.camera                                        2       33.5       33.5      205.1      17.6   0.2%
com.android.contacts                                        3       33.3       33.3      345.4      19.8   0.2%
com.google.android.inputmethod.latin.appcontext.provider     1       32.4       32.4       84.3      32.4   0.2%
com.transsion.atomiccore → com.transsion.atomicbrain        1       31.3       31.3       31.3      31.3   0.2%
com.hoffnung.firebaseinitprovider                           1       31.3       31.3      393.5      31.3   0.2%
com.android.phone                                           4       30.9       30.9       60.9      19.2   0.2%
provider:tech.palm.find.common.InnerDataProvider            1       30.6       30.6      235.7      30.6   0.2%
com.transsion.aivoiceassistant                              1       28.9       28.9      451.0      28.9   0.2%
com.transsion.atomicbrain.tds.channel.provider              1       28.8       28.8      816.1      28.8   0.2%
android → com.transsion.microintelligence                   1       28.4       28.4       44.9      28.4   0.2%
com.android.se                                              1       27.1       27.1       27.1      27.1   0.2%
com.transsion.TrancareProvider                              1       25.9       25.9      104.2      25.9   0.2%
android.net.wifi.action.WIFI_SCAN_AVAILABILITY_CHANGED      1       23.7       23.7       23.7      23.7   0.2%
android.net.wifi.p2p.STATE_CHANGED                          1       23.2       23.2       23.2      23.2   0.2%
com.transsion.tranradionet.TranTelephonyProvider            1       21.1       21.1       21.1      21.1   0.1%
com.mediatek.ims                                            1       20.4       20.4       20.4      20.4   0.1%
com.android.nfc.androidx-startup                            1       19.5       19.5      284.5      19.5   0.1%
com.transsion.locknotification.NotificationCfgProvider      5       19.4       19.4       58.9      11.3   0.1%
android.app.action.DEVICE_POLICY_MANAGER_STATE_CHANGED      2       16.3       16.3       18.9      13.7   0.1%
android.net.wifi.SCAN_RESULTS                               3       16.0       16.0       16.0      11.1   0.1%
com.transsion.aivoiceassistant.provider.GdprContentProvider     1       15.9       15.9      314.4      15.9   0.1%
com.transsion.microintelligence.FileShareProvider           1       15.8       15.8      112.4      15.8   0.1%
android.os.action.POWER_SAVE_TEMP_WHITELIST_CHANGED         6       15.0       15.0       15.0       9.7   0.1%
com.google.android.setupwizard                              4       14.5       14.5       30.8       9.3   0.1%
com.transsion.sru.track.reboot                              2       13.5       13.5       13.5      13.1   0.1%
signal_predict_tranradionet                                 1       12.8       12.8       19.3      12.8   0.1%
com.google.android.as.androidx-startup                      1       12.5       12.5      507.0      12.5   0.1%
com.transsion.atomiccore.action.bind_service.island         3       11.2       11.2       11.2       7.7   0.1%
android.intent.action.BATTERY_LEVEL_CHANGED                 1       11.1       11.1       11.1      11.1   0.1%
com.android.stk.androidx-startup                            1       10.9       10.9       98.2      10.9   0.1%
cellbroadcasts-app                                          1        9.7        9.7       60.0       9.7   0.1%
com.transsion.atomic.client.channel.provider                3        9.3        9.3       83.7       6.7   0.1%
com.android.settings.FileShareProvider                      1        8.6        8.6       26.2       8.6   0.1%
com.transsion.tranfacmode                                   1        8.3        8.3        8.3       8.3   0.1%
android.telephony.action.DEFAULT_SMS_SUBSCRIPTION_CHANGED     1        8.2        8.2        8.2       8.2   0.1%
com.transsion.camera.SpecialTypesProvider                   1        7.7        7.7      280.6       7.7   0.1%
android.os.storage.action.VOLUME_STATE_CHANGED              2        7.3        7.3        7.3       4.5   0.0%
com.google.android.setupwizard → com.google.android.setupwizard     1        7.2        7.2      103.0       7.2   0.0%
com.mediatek.intent.action.RADIO_STATE_CHANGED              3        7.0        7.0        7.0       4.8   0.0%
mediatek.intent.action.BATTERY_NORMAL                       1        6.5        6.5        6.5       6.5   0.0%
tech.palm.find.common.InnerDataProvider                     1        6.2        6.2       38.2       6.2   0.0%
com.android.se → com.android.se                             1        6.2        6.2        6.2       6.2   0.0%
com.android.server.action.NETWORK_STATS_UPDATED             3        5.9        5.9        5.9       5.3   0.0%
android.intent.action.ACTION_DEFAULT_DATA_SUBSCRIPTION_CH...     1        5.6        5.6        5.6       5.6   0.0%
cellbroadcast-legacy                                        1        5.4        5.4       17.4       5.4   0.0%
android → com.android.systemui                              2        5.0        5.0        5.0       3.2   0.0%
android.net.wifi.supplicant.CONNECTION_CHANGE               1        4.9        4.9        4.9       4.9   0.0%
android                                                     1        4.8        4.8       24.6       4.8   0.0%
android.os.action.USER_RESTRICTIONS_CHANGED                 1        4.6        4.6        4.6       4.6   0.0%
com.transsion.log.ATHENA_STATE_CHANGED                      1        4.5        4.5        4.5       4.5   0.0%
com.transsion.launcher3.settings                            1        4.2        4.2       20.6       4.2   0.0%
com.android.systemui → com.android.systemui                 1        4.2        4.2       25.7       4.2   0.0%
android.net.wifi.supplicant.STATE_CHANGE                    2        3.8        3.8        3.8       2.1   0.0%
com.android.providers.settings                              1        3.4        3.4        5.7       3.4   0.0%
android.net.wifi.WIFI_STATE_CHANGED                         2        3.0        3.0        3.0       1.7   0.0%
android.os.action.POWER_SAVE_WHITELIST_CHANGED              1        3.0        3.0        3.1       3.0   0.0%
android.intent.action.MAIN                                  1        2.9        2.9        2.9       2.9   0.0%
com.transsion.tcs.channel.provider                          1        2.7        2.7        2.7       2.7   0.0%
provider:media                                              3        2.6        2.6      490.1       1.4   0.0%
androidx.legacy.coreutils.androidx-startup                  1        2.6        2.6       10.1       2.6   0.0%
com.transsion.multiwindow.notipkgprovider                   1        2.5        2.5        2.5       2.5   0.0%
com.transsion.operatorassistant.dataprovider                1        2.4        2.4      184.5       2.4   0.0%
com.transsion.atomiccore.action.service_info.changed.island     2        2.0        2.0        2.0       1.0   0.0%
android.intent.action.ACTION_DEFAULT_VOICE_SUBSCRIPTION_C...     1        1.9        1.9        1.9       1.9   0.0%
com.google.android.setupwizard.testprovider                 2        1.8        1.8       34.7       1.5   0.0%
tech.palm.find.vsim.VsimCheckProvider                       1        1.7        1.7      244.1       1.7   0.0%
android.se.omapi.action.SECURE_ELEMENT_STATE_CHANGED        2        1.7        1.7        1.7       1.1   0.0%
android.intent.action.MEDIA_CHECKING                        1        1.4        1.4        1.4       1.4   0.0%
android.media.VIBRATE_SETTING_CHANGED                       2        1.1        1.1        1.1       1.0   0.0%
com.android.systemui.fileprovider                           1        1.0        1.0       22.2       1.0   0.0%
android.hardware.display.action.WIFI_DISPLAY_STATUS_CHANGED     1        0.8        0.8        0.8       0.8   0.0%
com.mediatek.ims.MTK_IMS_SERVICE_UP                         1        0.8        0.8        0.8       0.8   0.0%
android.location.PROVIDERS_CHANGED                          1        0.7        0.7        0.7       0.7   0.0%
media                                                       1        0.6        0.6      246.8       0.6   0.0%
com.mediatek.action.UNREAD_INIT                             1        0.6        0.6        0.6       0.6   0.0%
android.hardware.usb.action.USB_STATE                       1        0.5        0.5        0.5       0.5   0.0%
android.media.INTERNAL_RINGER_MODE_CHANGED_ACTION           1        0.4        0.4        5.7       0.4   0.0%
ACTION_THEME_COLOR_CHANGE                                   1        0.3        0.3        0.3       0.3   0.0%
com.transsion.splitscreensetting                            1        0.3        0.3       59.0       0.3   0.0%
android.media.RINGER_MODE_CHANGED                           1        0.3        0.3        0.3       0.3   0.0%

=== By API kind (hold thread-ms) ===
bindService                      3608.0
Start proc                       3162.1
getContentProvider               2372.1
updateOomAdj                     1938.7
attachApplication                1818.9
startService                     1337.0
broadcastIntent                   621.2
publishContentProviders           378.5

=== Top 30 single holds ===
+ 17300.9ms hold=  300.0ms thr=ActivityManager        [com.google.android.as] Start proc: com.google.android.as
+ 14938.9ms hold=  265.8ms thr=binder:1917_F          [attachApplication (target app)] AIDL::java::IActivityManager::attachApplication::server
+ 10720.0ms hold=  232.9ms thr=ActivityManager        [com.transsion.atomicbrain] Start proc: com.transsion.atomicbrain
+ 18941.1ms hold=  217.0ms thr=ActivityManager        [com.transsion.aivoiceassistant:voiceinteractionservice] Start proc: com.transsion.aivoiceassistant:voiceinteractionservice
+ 16345.2ms hold=  184.1ms thr=binder:1917_12         [com.transsion.kolun.oxygenbus2.serviceBinder] getContentProvider: com.transsion.kolun.oxygenbus2.serviceBinder
+ 12819.3ms hold=  170.9ms thr=binder:1917_4          [com.google.android.gms*] startService: intent=Intent { flg=0x89000010 pkg=com.google.android.gms cmp=com.google.android.gms/.gcm.GcmService (has 
+ 14717.8ms hold=  168.4ms thr=ActivityManager        [tech.palm.find:remote] Start proc: tech.palm.find:remote
+ 19496.0ms hold=  142.2ms thr=ActivityManager        [com.android.printspooler] Start proc: com.android.printspooler
+ 19355.2ms hold=  135.4ms thr=ActivityManager        [com.hoffnung.mobile.service] Start proc: com.hoffnung.mobile.service
+  6681.5ms hold=  133.8ms thr=ActivityManager        [com.transsion.launcher3] Start proc: com.transsion.launcher3
+  2239.7ms hold=  125.8ms thr=ActivityManager        [com.transsion.thunderback] Start proc: com.transsion.thunderback
+ 18416.9ms hold=  121.6ms thr=android.fg             [com.google.android.gms (Location)] bindService:{com.google.android.gms/com.google.android.location.network.NetworkLocationService}
+  4201.4ms hold=  115.0ms thr=ActivityManager        [com.transsion.microintelligence] Start proc: com.transsion.microintelligence
+ 21501.4ms hold=  113.9ms thr=binder:1917_4          [com.google.android.gms*] startService: intent=Intent { act=com.google.android.location.internal.GMS_NLP xflg=0x4 pkg=com.google.android.gms (has 
+ 13373.7ms hold=  111.4ms thr=binder:1917_1B         [com.google.android.gms*] bindService:{com.google.android.gms/com.google.android.gms.chimera.PersistentDirectBootAwareApiService}
+ 16594.5ms hold=  106.8ms thr=ActivityManager        [com.google.android.providers.media.module] Start proc: com.google.android.providers.media.module
+ 21385.6ms hold=  106.3ms thr=ActivityManager        [android.process.media] Start proc: android.process.media
+  3628.1ms hold=  106.0ms thr=ActivityManager        [com.transsion.keyguardgesture] Start proc: com.transsion.keyguardgesture
+ 17742.8ms hold=  103.9ms thr=android.bg             [com.android.printspooler] bindService:{com.android.printspooler/com.android.printspooler.model.PrintSpoolerService}
+ 19808.6ms hold=  102.0ms thr=ActivityManager        [com.android.nfc] Start proc: com.android.nfc
+ 18003.3ms hold=  100.0ms thr=binder:1917_16         [attachApplication (target app)] AIDL::java::IActivityManager::attachApplication::server
+ 17797.4ms hold=   98.8ms thr=android.fg             [com.google.android.gms (Location)] bindService:{com.google.android.gms/com.google.android.location.internal.server.HardwareArProviderService}
+  2048.7ms hold=   96.1ms thr=binder:1917_5          [com.transsion.thunderback.notipkgprovider] getContentProvider: com.transsion.thunderback.notipkgprovider
+ 17979.1ms hold=   94.4ms thr=binder:1917_12         [system_server (OomAdj)] updateOomAdj_unbindService
+ 15889.4ms hold=   92.6ms thr=binder:1917_C          [tech.palm.find] bindService:{tech.palm.find/com.transsion.athena.aidl.AthenaTrackService}
+ 19341.2ms hold=   88.7ms thr=binder:1917_12         [attachApplication (target app)] AIDL::java::IActivityManager::attachApplication::server
+ 19863.1ms hold=   87.3ms thr=binder:1917_B          [com.google.android.gms*] bindService:{com.google.android.gms/com.google.android.gms.auth.account.authenticator.GoogleAccountAuthenticatorService}
+ 11788.1ms hold=   86.1ms thr=ActivityManager        [com.google.android.ext.services] Start proc: com.google.android.ext.services
+ 17176.7ms hold=   84.9ms thr=binder:1917_A          [provider:tech.palm.find.common.SwitchProvider] getContentProvider: tech.palm.find.common.SwitchProvider
+  6827.0ms hold=   84.1ms thr=binder:1917_2          [attachApplication (target app)] AIDL::java::IActivityManager::attachApplication::server
```


## 6. 根因（一句话）

**环境**：解锁前后 AMS 估持锁被 **GMS（~25%）与传音/Hoffnung/Palm 等 OEM（~26%）** 双线拉满，再叠 OomAdj/attach 与 settings getCP；合计线程·ms ~15s、合并墙钟 ~11s（§5d）。  
**触发**：phone 主线程初始化期反复 sync `registerReceiverWithFeature`，成为 waiter（不在持锁榜）。  
**放大**：MTK（如 `MtkSuppServHelper`）等注册落在 60s+ 风暴心。  

AOSP 17 模拟器对照：同样有大量主线程 sync binder 与 ~70 次 registerReceiver，但峰值仅百毫秒级、无 ANR → **差在锁等待被放大到秒级**。

---

## 7. 优化建议（对着第 5 节 client 开刀）

原则：**先削制造锁的 client，再削 phone 暴露面。** 危险窗 = `USER_UNLOCKED` 前后约 15–30s。

### 7.1 P0 · 削锁（对应 §5.3）

1. **GMS**：Location / Chimera Persistent* 错峰；限制短间隔重复 bringUp（估持锁份额 ~25%，§5d）。  
2. **AdsId**：禁止 oemcore / oemcare / oemfind 等在 `Application.onCreate`/解锁广播里同步取号；进程内或平台缓存。 **不** ban AdvertisingIdService。  
3. **OEM（与 GMS 同级 ~26%）**：oxygenbus、atomicbrain / aivoice、Hoffnung RemoteConfig/DeviceInfo、Palm find、AiService 与 GMS **错峰**；Provider 预热/异步；压 attach 并发。  
4. **settings**：查首次 getCP 锁内 IO，预热或缩短锁内路径（真持锁 ~0.59s，勿被墙钟秒级误导）。

实现：Boot phase 闸 / 包级延迟组件清单（厂商已有能力则复用）。

落地时建议开三张单，避免一口锅：

| 工单 | 对接 | 交付物 |
|:---|:---|:---|
| 开机 AMS 安静窗 | 系统策略 / GMS 集成 | phase 开关 + 白名单 + 回归 trace |
| 自研冷启治理 | oemai / oemassist / 云服务 / 广告 | 禁止早取 GAID 清单 + getCP 错峰 |
| Telephony 主线程 | 电话 / MTK | 注册线程迁移 + 非关键 Receiver 延后表 |

### 7.2 P1 · phone / MTK 暴露面

1. `registerReceiver` 勿在主线程串行刷（改 Handler/工作线程发起——IPC 仍 sync，但不堵 main）。  
2. UT_TEST / Gwsd 等非通话关键注册挪出风暴心。  

### 7.3 明确不做

| 做法 | 原因 |
|:---|:---|
| 延后整个 SystemUI | 体验差；锁主力仍在 GMS/自研/settings；且本例长切片线程在 Sleep 等锁，不靠多抢 CPU 缩短等待（见 §5b/§5c） |
| 只提前 phone | 已是 persist；消除不了事件型晚期注册与锁风暴重叠 |
| 永久 disable AdsId | 合规/生态风险 |

### 7.4 合入门禁

相对 unlock 前 5s～后 20s：

1. phone 主线程 binder 峰值 **&lt;300ms**（本例 1168ms）  
2. 长 bind+getCP 累计相对基线明显下降（建议 ≥40%）  
3. 连续冷开无 `am_anr:com.android.phone`  
4. 必须带优化前后 Perfetto 对照。

门禁未过不得合入主干；临时 cherry-pick 到用户版本必须标注「环境根因未关闭」。  

---

补充验收口径（写进测试用例）：

- 基线包：优化前同机型冷开 Perfetto 至少 3 份，取 phone 主线程 binder 峰值中位数与 bind/getCP≥100ms 累计中位数。
- 优化包：同样条件 3 份以上；峰值与累计均优于基线，且无 phone am_anr。
- 若只做了 phone 侧改动而 GMS/自研峰值未降：记为「暴露面缓解、环境未解」，不得宣称根因已关闭。

## 8. 验证 SOP（按主线跑一遍）

1. 锚定 Start proc phone、finishUserUnlocked / USER_UNLOCKED、am_anr。  
2. 主线程：Running vs S vs binder transaction 占比。  
3. 长 binder → flow → 是否 `registerReceiverWithFeature` + contention owner API。  
4. 危险窗 SS：bind/getCP/attach 按线程累计排序。  
5. startService `caller=` / unbind `from` / 目标包名 → 填 client 表（包+pid）。  
6. 估持锁 by 目标/caller（墙钟 − 同线程 contention）→ 大类份额 + Top 细项（对照 §5d / `_assets/ams_hold_by_proc_result.txt`）。  
7. 优化后重复 2–6 对比。

---

整条链跑通后，会议结论应能用三行写完：主线程在等什么接口；锁上最长的三笔业务是什么；对应 client 包与责任人是谁。写不出第三行，说明还停在症状层。

## Takeaway

1. 先画 **Start proc → am_anr** 时间线，再拆主线程 **Running / Sleep / Binder**。  
2. 本例主线程 ~22s 的大头是 **Sleep 等 sync Binder**，不是本地业务/HTTP。  
3. 对端是 **AMS 大锁**，不是 binder starve。  
4. 持锁排序后按 **caller/unbind/目标包+pid** 追 client；估持锁大类：**OEM ~26% ≈ GMS ~25%**，再叠 OomAdj/attach；**phone 不在持锁榜**（§5d）。  
5. 优化 = **GMS + OEM 双线削锁 + 收敛 phone 主线程注册**；不延后整进程 SystemUI。
6. 本窗整机 CPU 近打满，SystemUI 约 **6.5%** Running；长 API 切片线程处于 **Sleep**，主因是 **等 AMS**，延后 SystemUI 释 CPU **缩短不了**这类等待。
7. 真持 AMS 通常 **80–150ms/段**（少数 finishAttach ~250ms）：时间主要在 **realStart 串行起服务 + oomAdj + 短 binder**，以及 getCP 锁内路径 / 嵌套非 AMS 锁；秒级是排队不是持锁（§5c）。窗内估持锁合计线程·ms **~15.2s**、合并墙钟 **~11.0s**（§5d）。



## 附：本篇与卷内其它 ANR 案例的分工

- 机制细节（超时阈值、检测器）在卷 4 第 31 章，本篇不重复教科书。
- 本篇只训练一条冷开场景的证据链：从受害主线程走到 AMS 持锁，再按 client 包/pid 拆锅。
- 读者走完 §1–§7，应能独立对下一份开机 Perfetto 填出「时间线表、主线程耗时表、持锁排序表、client 定责表、估持锁 by 进程表」；填不出哪一张，就说明对应步骤的数据还没取全。

## 前置 / 下一步

- 机制：[卷4·31 ANR 深度](../../04-卷4-稳定性症状/31-ANR%20深度/index.md)；[卷3·24 Perfetto](../../03-卷3-调查工具/24-Perfetto%20全栈使用/index.md)  
- 下一步：把 §7 落成 boot phase 配置 + AdsId 调用方静态扫描清单，用门禁回归

## 对账表

| 断言 | 状态 | 依据 |
|:---|:---|:---|
| 主线程大头为 sync Binder / Sleep | 已校对 | Trace2 thread_state + binder 合计 |
| 阻塞接口为 registerReceiverWithFeature | 已校对 | flow + AIDL slice |
| SS 侧主因 AMS 锁而非 binder starve | 已校对 | contention + binder Running |
| 持锁 Top 为 Location/Chimera/settings/oemai/oemassist 等 | 已校对 | 55–67s ≥100ms 排序 |
| 估持锁大类 OEM≈26% / GMS≈25%；合计线程·ms 15.2s、合并墙钟 11.0s | 已校对 | §5d；`_assets/ams_hold_by_proc_result.txt` |
| phone 不在持锁榜（窗内估持锁 ~31ms） | 已校对 | 同上明细 |
| AdsId client 含 oemcore/oemfind/oemcare | 已校对 | unbind from … |
| startPersistentApps 早于 USER_UNLOCKED | 已校对 | 44.25s vs 62.89/63.32s |
| SystemUI Running 约占全机 6.5%；长切片线程以 Sleep 为主 | 已校对 | thread_state 44–66 / API 墙钟窗 |
| ≥200ms API 切片约 90%+ 为等 AMS；真持锁多 80–150ms | 已校对 | 墙钟−max contention；finishAttach/realStart/getCP 嵌套拆账 |
| 优化后复现率 | 待确认 | 需合入后回归 |
