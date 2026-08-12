---
title: cgroup × oom_adj × CPU × IO 调度组串联图
hide:
  - toc
---

# cgroup × oom_adj × CPU × IO 调度组串联图

以 **OomAdj 时机** 为主轴：一次组件状态变化如何并行落到 `oom_score_adj`、`cpuctl` / `cpuset`、`blkio`——面试口述「调度组」时用。

[全屏打开交互图](cgroup-oomadj-cpu-io-map.html){ target=_blank }

<div class="jk-html-map" markdown="0">
<iframe src="../cgroup-oomadj-cpu-io-map.html" title="cgroup × oom_adj × CPU × IO 调度组串联图" loading="lazy"></iframe>
</div>

静态资源：同目录 [`cgroup-oomadj-cpu-io-map.html`](cgroup-oomadj-cpu-io-map.html)。
