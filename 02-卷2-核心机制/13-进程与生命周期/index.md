# 13 · 进程管理 · 章导航

> **共 32 篇正文 + 4 个子章 + 1 个章总览 + 1 个章导航**
>
> 章定位详见 [README.md](./README.md)

## 子章目录

### [13.A · Framework 进程与生命周期](./13.A-Framework进程与生命周期/)
> 8 篇 · AMS 冷启动 / Zygote fork / ART 内世界 / Kernel 接口 / 调度风险 / 进程稳定性收口
>
> **导读**：[00-系列导读.md](./13.A-Framework进程与生命周期/00-系列导读.md)

### [13.B · Kernel 进程子系统](./13.B-Kernel进程子系统/)
> 13 篇 · task_struct / fork / execve / CFS / 多核调度 / cgroup_v2 / 信号 / IPC / 调试
>
> **导读**：[00-系列导读.md](./13.B-Kernel进程子系统/00-系列导读.md)

### [13.C · 杀进程专题](./13.C-杀进程专题/)
> 5 篇 · AMS 触发到进程退出的全链路 + do_exit 9 步 + 慢根因 + 监控治理 + Framework 视角实战
>
> **导读**：[00-系列导读.md](./13.C-杀进程专题/00-系列导读.md)

### [13.D · cgroup 横切专题](./13.D-cgroup横切专题/)
> 6 篇 · cgroup 演进 / 抽象 / 三大资源维度 / Android 17 树 / OOM/Throttle/杀进程 / 可观测性
>
> **导读**：[00-系列导读.md](./13.D-cgroup横切专题/00-系列导读.md)

## 文件清单

### 13.A · Framework 进程与生命周期（8 篇 + 1 导读）

- [00-系列导读](./13.A-Framework进程与生命周期/00-系列导读.md)
- [01-进程总览：从点图标看app进程的诞生消亡与全栈抽象](./13.A-Framework进程与生命周期/01-进程总览：从点图标看app进程的诞生消亡与全栈抽象.md)
- [02-AMS-冷启动判定与进程启动链路](./13.A-Framework进程与生命周期/02-AMS-冷启动判定与进程启动链路.md)
- [03-Zygote-Android进程工厂](./13.A-Framework进程与生命周期/03-Zygote-Android进程工厂.md)
- [04-应用进程首生-fork到ActivityThread](./13.A-Framework进程与生命周期/04-应用进程首生-fork到ActivityThread.md)
- [05-ART进程内世界：JIT-AOT与GC](./13.A-Framework进程与生命周期/05-ART进程内世界：JIT-AOT与GC.md)
- [06-Framework视角的Kernel进程接口_procfs_cgroup_pidfd](./13.A-Framework进程与生命周期/06-Framework视角的Kernel进程接口_procfs_cgroup_pidfd.md)
- [07-调度与资源：CFS与进程生死](./13.A-Framework进程与生命周期/07-调度与资源：CFS与进程生死.md)
- [08-进程稳定性风险全景与跨层治理](./13.A-Framework进程与生命周期/08-进程稳定性风险全景与跨层治理.md)

### 13.B · Kernel 进程子系统（13 篇 + 1 导读）

- [00-系列导读](./13.B-Kernel进程子系统/00-系列导读.md)
- [01-进程子系统全景与边界契约](./13.B-Kernel进程子系统/01-进程子系统全景与边界契约.md)
- [02-task_struct全景拆解](./13.B-Kernel进程子系统/02-task_struct全景拆解.md)
- [03-进程的诞生_fork_clone_vfork](./13.B-Kernel进程子系统/03-进程的诞生_fork_clone_vfork.md)
- [04-进程的执行_execve与程序加载](./13.B-Kernel进程子系统/04-进程的执行_execve与程序加载.md)
- [05-进程的退出_do_exit与资源回收](./13.B-Kernel进程子系统/05-进程的退出_do_exit与资源回收.md)
- [06-调度基础架构_调度类与上下文切换](./13.B-Kernel进程子系统/06-调度基础架构_调度类与上下文切换.md)
- [07-CFS调度器_vruntime与红黑树](./13.B-Kernel进程子系统/07-CFS调度器_vruntime与红黑树.md)
- [08-调度扩展_RT_Deadline_Idle](./13.B-Kernel进程子系统/08-调度扩展_RT_Deadline_Idle.md)
- [09-多核调度_SMP负载均衡_EAS](./13.B-Kernel进程子系统/09-多核调度_SMP负载均衡_EAS.md)
- [10-cgroup_v2_内核里的资源控制器](./13.B-Kernel进程子系统/10-cgroup_v2_内核里的资源控制器.md)
- [11-信号机制_从产生到投递](./13.B-Kernel进程子系统/11-信号机制_从产生到投递.md)
- [12-进程间通信_pipe_fifo_shm_futex_Binder](./13.B-Kernel进程子系统/12-进程间通信_pipe_fifo_shm_futex_Binder.md)
- [13-进程调试与稳定性关联](./13.B-Kernel进程子系统/13-进程调试与稳定性关联.md)

### 13.C · 杀进程专题（5 篇 + 1 导读）

- [00-系列导读](./13.C-杀进程专题/00-系列导读.md)
- [01-杀进程全链路：从AMS触发到进程完全退出](./13.C-杀进程专题/01-杀进程全链路：从AMS触发到进程完全退出.md)
- [02-do_exit内部9个sub-step深潜](./13.C-杀进程专题/02-do_exit内部9个sub-step深潜.md)
- [03-杀进程慢的真正根因：诱因-根因-证伪](./13.C-杀进程专题/03-杀进程慢的真正根因：诱因-根因-证伪.md)
- [04-杀进程监控与治理：ftrace-perfetto-告警-治理](./13.C-杀进程专题/04-杀进程监控与治理：ftrace-perfetto-告警-治理.md)
- [05-杀进程慢的根因定位实战](./13.C-杀进程专题/05-杀进程慢的根因定位实战.md)

### 13.D · cgroup 横切专题（6 篇 + 1 导读）

- [00-系列导读](./13.D-cgroup横切专题/00-系列导读.md)
- [01-cgroup的诞生与历史演进_从2006到Android17](./13.D-cgroup横切专题/01-cgroup的诞生与历史演进_从2006到Android17.md)
- [02-cgroup核心抽象_subsys_css_cftype_cgroup_file](./13.D-cgroup横切专题/02-cgroup核心抽象_subsys_css_cftype_cgroup_file.md)
- [03-cgroup三大资源维度的统一抽象_Process_Memory_IO](./13.D-cgroup横切专题/03-cgroup三大资源维度的统一抽象_Process_Memory_IO.md)
- [04-Android17_cgroup树与libprocessgroup](./13.D-cgroup横切专题/04-Android17_cgroup树与libprocessgroup.md)
- [05-cgroup与稳定性的核心关系_OOM_Throttle_杀进程](./13.D-cgroup横切专题/05-cgroup与稳定性的核心关系_OOM_Throttle_杀进程.md)
- [06-cgroup可观测性全景与风险地图_实战收口](./13.D-cgroup横切专题/06-cgroup可观测性全景与风险地图_实战收口.md)

---

**返回**：[卷 2 核心机制](../index.md) · [章总览](./README.md)
