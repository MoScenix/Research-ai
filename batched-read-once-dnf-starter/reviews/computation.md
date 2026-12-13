# 小规模精确核验

## 模型与状态

给定一个非空的 read-once DNF，所有变量独立公平，变量查询各付 1。每轮同步返回固定批次的全部结果。允许在轮末提前给出真值，并要求对每一个完整赋值正确。相同宽度分拆的公式仅相差比特重命名，因此每个非降序正整数宽度列表取一个代表。

对部分赋值 `(Z,O)`，$Z$ 和 $O$ 分别是已知为 0 和已知为 1 的变量集合。查询 $S$ 的结果中，$A\subseteq S$ 是本轮新得到的 1。确切的 Bellman 递推为

$$
V_h(Z,O)=\min_{\varnothing\ne S\subseteq U}
\left( |S|+2^{-|S|}\sum_{A\subseteq S}V_{h-1}(Z\cup(S\setminus A),O\cup A) \right),
$$

其中 $U$ 是未知集合。真值已定时取 0，未定且 $h=0$ 时不可行。轮数为上限，空批可省略。根节点逐比特最优值由独立的单变量递推计算，每步在两个等概率后继的平均值上加 1。各结果均用 Python 标准库的 `Fraction` 求得。

## 末轮与最优值对拍

每个部分赋值均直接枚举所有一致补全。从真值表中寻找仅在某未知位取值不同、且公式真值相反的成对补全，每个出现于这种见证中的坐标都是必查位。投影到所有必查位后，同投影的完整赋值真值均相同，直接核验了充分性。该集合与合取项规则逐状态对照。答案已经确定时为空，其余状态为未见 0 的全部项中尚未查询的变量之并。最后核验 Bellman 的独立单轮最优值等于该集合的大小。

在 $1\le n\le8$ 的 66 个宽度分拆上，所有 187,374 个部分赋值均通过检查。两轮 Bellman 值与[等成本交换和前缀公式](two_round_exact.md)相同，逐比特 Bellman 值与逐项按宽度排序的策略期望相同。同时检查了 $0<\mathrm{OPT}_{\rm seq}\le\mathrm{OPT}_2\le\mathrm{OPT}_1=n$。在每个分拆上比较了全批次递推和每个状态都只容许全查前缀的递推，轮数取 $1$ 至 $\min(4,n)$。254 个公式与轮数的组合全部一致。

| 宽度分拆 | 公式类型 | $\mathrm{OPT}_1$ | $\mathrm{OPT}_2$ | $\mathrm{OPT}_{\rm seq}$ | $\mathrm{OPT}_2/\mathrm{OPT}_{\rm seq}$ |
| --- | --- | ---: | ---: | ---: | ---: |
| $(8)$ | 单项 AND | $8$ | $7/2$ | $255/128$ | $448/255$ |
| $(1,1,1,1,1,1,1,1)$ | 全单项 OR | $8$ | $7/2$ | $255/128$ | $448/255$ |
| $(1,3,4)$ | 混合宽度 | $8$ | $17/4$ | $345/128$ | $544/345$ |
| $(2,2,2,2)$ | 等宽多项 | $8$ | $6$ | $525/128$ | $256/175$ |

完整结果保存于 [batched_bellman_results.txt](../checks/batched_bellman_results.txt)。最后一列是按项给出的一种最优首轮查询深度，由前缀公式计算。例如 $(1,3,4)$ 使用 $(1,0,1)$。第一项为 1 就当轮结束，第一项为 0 时补查宽 3 项，且仅在宽 4 项的首位为 1 时补查其余三位，成本 $2+(3+3/2)/2=17/4$。

## 较大输入上的两轮比值

用前缀公式穷举 $1\le n\le20$ 的 2,713 个宽度分拆。每个 $n$ 的一个最大者是全单项 OR，并列最大者的数目为 $n$。例如 $n=8$ 时最大比值为 $448/255$，$n=20$ 时为 $524288/209715$。该扫描使用前缀定理与已知的逐项最优式。逐比特和逐批 Bellman 的完全对拍范围为 $n\le8$。渐近极值与分层下界仍由一般证明确定。逐行最大值和并列计数见 [two_round_frontier_results.txt](../checks/two_round_frontier_results.txt)。

## 复现

```sh
/usr/bin/time -p python3 checks/check_observations.py
python3 checks/check_batched_bellman.py > checks/batched_bellman_results.txt
python3 checks/check_batched_bellman.py --max-variables 0 --frontier-max 20 > checks/two_round_frontier_results.txt
```

Python 3.14.6，macOS 27.2.1（26B131），Darwin arm64，无第三方依赖。已有观测脚本复跑得到 `Verified 90 cases using exact rational arithmetic.`，壁钟时间 0.07 秒。新增 Bellman 核验约 9.31 秒，前缀扫描约 0.22 秒。时间随环境变化。基线脚本和结果文件保留原样。
