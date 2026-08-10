# 16 · IO 与存储

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` LTS
>
> **角色**：卷 2 核心机制 · IO 与存储专题章
>
> **强依赖**：卷 1 §02 AOSP 源码结构 · 卷 1 §04 Linux Kernel 基础 · 卷 2 §13 进程管理（13.B Kernel 进程 / 13.D cgroup）· 卷 2 §15 内存管理（Page Cache）· 卷 2 §22 四大组件
>
> **不重复**：进程 IO 行为（D 状态 / iowait）→ 卷 2 §13；Page Cache 与内存回收 → 卷 2 §15.A；四大组件 Scoped Storage → 卷 2 §22.D；本卷 16 章**只讲"IO 子系统核心 + Android 存储栈 + Device Mapper"3 个主题**。

## 章定位

IO 是 Android 设备"又快又稳"的基础——UFS 4.0 / NVMe 顺序读 4GB/s，Page Cache 命中率 90%+，FUSE / sdcardfs / StorageManager 跨进程调度。本卷 16 章拆 3 个子章：

## 子章导航

### 16.A · IO 子系统核心（12 篇 · Kernel 视角）
- A01 IO 子系统总览：从进程 read/write 到磁盘
- A02 IO 调度器与多队列架构
- A03 Block 层核心机制：bio / request / plug / merge / throttle
- A04 IO 优先级与 cgroup IO 控制器
- A05 IO 与内存的深度耦合：Page Cache 脏页回写 / 回收 / swap-IO
- A06 IO 与进程的深度耦合：D 状态 / iowait / IO-hang / 进程阻塞
- A07 VFS 核心数据结构：super_block / inode / dentry / file
- A08 file_operations 多态分发机制
- A09 路径解析与挂载机制：path_lookup / mount namespace / overlay
- A10 页缓存机制：Page Cache / address_space / 脏页回写
- A11 eBPF 在 IO 性能分析中的实战

### 16.B · Android 存储栈（25 篇 · FWK 视角）
- B01 文件系统是什么 + 12 类类型
- B02 Android 设备分区与 FS 选型
- B03 Android 文件树全貌 完整挂载点表
- B04 5 大管理职责 × 4 层物理架构矩阵
- B05 一个文件的双重视角：open / read 时序走查
- B06 Android FS 演进史：从 ext4 到 FUSE passthrough 20 年
- B07 程序加载与链接的 IO 路径：execve → AOT mmap
- B08 Android 存储栈：FUSE / sdcardfs / StorageManager / 块设备
- B09 存储设备与 IO 性能：UFS / eMMC / NVMe
- B10 IO 稳定性风险全景与诊断工具链
- B11 内存映射文件机制：mmap / 缺页 / Android 应用
- B12 ext4 文件系统架构
- B13 f2fs 文件系统特性
- B14 erofs 与只读压缩
- B15 块设备层与 FS 交互：submit_bio / IO 调度
- B16 动态分区与 APEX super 分区
- B17 StorageManager + Vold 守护进程链路
- B18 Scoped Storage 与文件访问：MediaStore / SAF / DocumentsProvider
- B19 FUSE 在 Android 中的应用
- B20 FUSE 死锁全景
- B21 Vold + MountService 跨进程故障模式
- B22 F2FS GC 与 Checkpoint 抖动
- B23 ext4 journal 满与 jbd2 阻塞
- B24 FBE 文件级加密启动慢
- B25 FS 稳定性诊断工具链 + 5 件套案例库

### 16.C · 存储设备与 Device Mapper（11 篇 · 设备映射层）
- C01 DM 开篇 · Device Mapper 是什么
- C02 DM 架构 · 双态协同
- C03 DM 原理 · 设备诞生与 IO 旅程
- C04 DM 启动 · 从无到有
- C05 DM 交互 · 与 Block 层双向奔赴
- C06 DM 5 大 Target 详解
- C07 DM Android 17 应用全景
- C08 DM 源码精读
- C09 DM 调优 · 性能与 pcache
- C10 DM 排障 · 实战体系

## 整体结构图

```
                ┌────────────────────────────┐
                │  16 · IO 与存储             │
                │  47 篇正文 + 3 子章        │
                └────────────┬───────────────┘
                             │
       ┌─────────────────────┼─────────────────────┐
       │                     │                     │
   ┌───▼────┐         ┌──────▼──────┐        ┌────▼────┐
   │ 16.A   │         │  16.B       │        │ 16.C    │
   │ IO 核心│         │  Android 栈 │        │  DM     │
   │ 11 篇  │         │  25 篇      │        │ 10 篇   │
   │ Kernel │         │  FWK        │        │  设备   │
   └────────┘         └─────────────┘        └─────────┘
```

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 16.A | 卷 2 §13.B | 13.B Kernel 进程 | D 状态进程 / IO 阻塞 |
| 16.A | 卷 2 §13.D | 13.D cgroup | blkio 视角 |
| 16.A | 卷 2 §15 | 15 内存管理 | Page Cache 内存耦合 |
| 16.B | 卷 2 §22 | 22 四大组件 | Scoped Storage 与 CP |
| 16.B | 卷 2 §23 | 23 程序加载 | mmap + AOT 文件 |

---

**返回**：[卷 2 核心机制](../index.md)
