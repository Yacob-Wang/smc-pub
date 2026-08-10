# 23 · 程序加载与执行（PLE · Program Loading & Execution）

> **基线**：AOSP ndroid-17.0.0_r1（API 37）+ Linux ndroid17-6.18 LTS
>
> **角色**：卷 2 核心机制 · 程序加载专题章
>
> **强依赖**：卷 1 §08 Zygote 与 ART 启动 · 卷 2 §13 进程管理（13.B Kernel fork/execve）· 卷 2 §20 ART 运行时（JIT/AOT/GC）
>
> **不重复**：卷 1 §08 Zygote 启动讲 zygote 进程本身；本卷 23 章讲 zygote fork 之后**新进程如何把代码装进地址空间并启动**。

## 章定位

"代码与数据从静态文件到运行时实例"的转换过程，**横跨 3 层**：
- **Linux 内核**：execve / 动态链接（linker64）/ mmap / 缺页
- **Android Runtime**：DEX / OAT / ClassLoader / 资源加载
- **Android Framework**：Zygote fork → ActivityThread → 第一帧

本卷 23 章**只讲"程序加载与执行"**这一主题，从底层 ELF 装载到 ART 运行时编译，再到进程启动全景。**14 篇正文一条主线**：

\\\
01 全景图 ─→ 02 ELF 格式 ─→ 03 linker64 ─→ 04 符号重定位 ─→ 05 init_array
   ↓
06 DEX/OAT ─→ 07 ClassLoader ─→ 08 类加载生命周期 ─→ 09 AOT/JIT 编译
   ↓
10 资源加载 ─→ 11 APK 容器 ─→ 12 进程启动全景 ─→ 13 进程类型差异 ─→ 14 加载失败速查
\\\

> **不在本卷 23 章的范围**：
> - **Zygote 进程模型本身** → 卷 1 §08 / 卷 2 §13.A
> - **ART 运行时机制**（JIT / AOT / GC / Oat 内部）→ 卷 2 §20
> - **Binder 跨进程通信** → 卷 2 §12
> - **冷启动性能优化** → 卷 1 §11 / 卷 5 §40
> - **应用启动与首帧**（更广的视角）→ 卷 1 §10

## 文件清单

| # | 标题 | 角色 |
|---|------|------|
| 01 | [程序加载与执行全景图-从execve到第一行Java代码](01-程序加载与执行全景图-从execve到第一行Java代码的完整链路.md) | 总览 |
| 02 | [ELF文件格式深度解析-从可执行文件到内核视角](02-ELF文件格式深度解析-从可执行文件到内核视角.md) | 格式 |
| 03 | [Bionic动态链接器-linker64的工作机制](03-Bionic动态链接器-linker64的工作机制.md) | 链接 |
| 04 | [符号解析与重定位-plt-got-relro全景](04-符号解析与重定位-plt-got-relro全景.md) | 链接 |
| 05 | [init_array与构造函数链-静态初始化的执行顺序](05-init_array与构造函数链-静态初始化的执行顺序.md) | 初始化 |
| 06 | [DEX-ODEX-VDEX格式-为mmap而生的字节码](06-DEX-ODEX-VDEX格式-为mmap而生的字节码.md) | 格式 |
| 07 | [ART-ClassLoader体系-从BootClassLoader到PathClassLoader](07-ART-ClassLoader体系-从BootClassLoader到PathClassLoader.md) | 加载 |
| 08 | [类加载生命周期-Loading-Linking-Initializing](08-类加载生命周期-Loading-Linking-Initializing.md) | 加载 |
| 09 | [AOT-JIT编译流水线-dex2oat与ART运行时编译](09-AOT-JIT编译流水线-dex2oat与ART运行时编译.md) | 编译 |
| 10 | [资源加载-AssetManager-ApkAssets-ResTable](10-资源加载-AssetManager-ApkAssets-ResTable.md) | 资源 |
| 11 | [APK容器解析-ZIP-arsc-资源ID体系](11-APK容器解析-ZIP-arsc-资源ID体系.md) | 资源 |
| 12 | [进程启动全景-Zygote-fork-第一帧](12-进程启动全景-Zygote-fork-第一帧.md) | 启动 |
| 13 | [不同进程类型的加载差异-zygote-system_server-app-native](13-不同进程类型的加载差异-zygote-system_server-app-native.md) | 启动 |
| 14 | [加载失败与启动期故障速查](14-加载失败与启动期故障速查.md) | 收口 |

## 阅读建议

### 30 分钟快速通道
1. 01 全景图（建立三栈协作模型）
2. 03 linker64（Bionic 动态链接的工作机制）
3. 12 进程启动全景（zygote fork → 第一帧）

### 系统学习顺序
`
01 全景图 → 02 ELF → 03 linker64 → 04 符号重定位 → 05 init_array
   ↓
06 DEX/OAT → 07 ClassLoader → 08 类加载生命周期 → 09 AOT/JIT
   ↓
10 资源加载 → 11 APK 容器 → 12 进程启动全景 → 13 进程类型差异
   ↓
14 加载失败速查（实战收口）
`

## 工程基线

| 项 | 值 |
|---|---|
| AOSP | ndroid-17.0.0_r1（API 37） |
| Linux Kernel | ndroid17-6.18 LTS |
| 工具栈 | rm64-linux-gnu-readelf / dexdump / aksmali / oatdump / pksigner |

## 跨章引用矩阵

| 本章 | 引用其他章 | 引用章节 | 引用原因 |
|------|-----------|---------|---------|
| 02 ELF | 卷 2 §13.B | 13.B-04 execve | ELF 是 execve 的加载对象 |
| 03 linker64 | 卷 2 §13.B | 13.B-04 execve | linker64 是 execve 后的第一个执行者 |
| 09 AOT/JIT | 卷 2 §20 | 20 ART 运行时 | ART 编译管线 |
| 12 启动全景 | 卷 2 §13.A | 13.A-03 Zygote | zygote fork 视角 |
| 12 启动全景 | 卷 2 §20 | 20 ART 运行时 | dex2oat / JIT / AOT 上下文 |
| 14 加载失败速查 | 卷 2 §13.C | 13.C 杀进程 | 启动失败 → 杀进程链 |

---

**返回**：[卷 2 核心机制](../index.md)
