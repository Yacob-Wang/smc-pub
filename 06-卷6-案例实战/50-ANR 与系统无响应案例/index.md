# 第 50 章　ANR 与系统无响应案例

> **所属卷**：卷 6　案例实战
> **章定位**：卷 4 第 31 / 35 / 36 章的落地——用真实 Perfetto/traces 训练「五秒内锁定阻塞点」。
> **工程基线**：AOSP 17.0.0_r1 + Linux 6.18 GKI；OEM 案例注明厂商差异

## 核心子节

- 50.1 / [E12 冷开机 phone 主线程 ANR：AMS 大锁与 registerReceiver](E12-冷开机phone主线程ANR-AMS锁与registerReceiver.md)（✅ 完成）
- 50.2 主线程 Binder 阻塞导致的 input ANR（待写）
- 50.3 ContentProvider 跨进程死锁（待写）
- 50.4 广播串行队列超时（待写）
- 50.5 Binder oneway 风暴引发的系统级卡顿（可交叉 [E08](../52-性能与整机稳定性案例/E08-Binder%20oneway风暴实战.md)）
- 50.6 InputDispatcher 卡死与无焦点窗口（可交叉 [E05](../52-性能与整机稳定性案例/E05-InputDispatcher卡死实战.md)）
- 50.7 方法论小结：trace 判读 → 锁链还原 → 根因修复

## 本章小结

ANR 案例训练的是「五秒内从 trace 中锁定阻塞点」的直觉——先分清受害者调用与持锁业务，再决定改 Telephony 还是改开机策略。

---

**状态**：🚧 撰写中（E12 已落地）
**关联**：卷 4·31 ANR 深度；卷 3·24 Perfetto
