# 17 · 网络与连接

> **基线**：AOSP `android-17.0.0_r1`（API 37）+ Linux `android17-6.18` LTS
>
> **角色**：卷 2 核心机制 · 网络与连接专题章
>
> **强依赖**：卷 1 §04 Linux Kernel 基础（系统调用）· 卷 2 §13 进程管理 · 卷 2 §22 四大组件
>
> **不重复**：进程 / 调度 / cgroup → 卷 2 §13；四大组件 → 卷 2 §22；本卷 17 章**只讲"网络与连接"——Socket 内核 + 网络栈与连接管理**。

## 章定位

Android 网络栈横跨 3 层：Kernel Socket 内核（system call 视角）→ Framework 网络栈（TCP/IP 协议 / DNS / DHCP / Connectivity）→ HAL WiFi/Mobile。本卷 17 章拆 2 个子章：

## 子章导航

### 17.A · Socket 内核（8 篇 · Kernel 视角）
- A01 Socket 总览
- A02 Socket 内核 API 与数据结构
- A03 Socket 连接生命周期
- A04 Socket 缓冲区与数据收发
- A05 listen_backlog 与连接队列
- A06 Unix Domain Socket 与 Android 使用
- A07 Socket 稳定性风险全景
- A08 Socket 诊断工具与治理体系

### 17.B · 网络栈与连接（9 篇 · FWK 视角）
- B1 网络栈总览：从 app-socket 到网卡的全链路
- B2 socket 与 epoll 的关系
- B02 TCP/IP 协议栈：SYN / ACK / FIN / RST 状态机
- B03 DNS / DHCP：从解析到连接的 5 秒流程
- B04 ConnectivityService：网络选路 / 评分 / 切换
- B05 netd / NetworkManagementService：网络策略
- B06 WiFi 协议栈：wpa_supplicant / HAL / 连接
- B07 Mobile-Data：RIL / 数据业务 / 漫游
- B08 网络栈诊断工具：tcpdump / ss / netstat / ping

## 整体结构图

```
                ┌────────────────────────────┐
                │  17 · 网络与连接            │
                │  17 篇正文 + 2 子章        │
                └────────────┬───────────────┘
                             │
                  ┌──────────┴──────────┐
                  │                     │
              ┌───▼────┐         ┌──────▼──────┐
              │ 17.A   │         │  17.B       │
              │ Socket │         │ 网络栈      │
              │  8 篇  │         │  9 篇       │
              │ Kernel │         │  FWK        │
              └────────┘         └─────────────┘
```

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 17.A | 卷 2 §13.B | 13.B Kernel 进程 | epoll 与 socket 关系 |
| 17.B | 卷 2 §22 | 22 四大组件 | 网络访问跨进程 |

---

**返回**：[卷 2 核心机制](../index.md)
