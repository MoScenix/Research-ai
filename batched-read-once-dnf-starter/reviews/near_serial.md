# 精确超额与按缺少轮数加速的复核

2026 年 12 月 13 日，上海时间。沿用[初始模型](../PROOF_DRAFT.md)、[残宽排序和分拆算法](residual_partition_dp.md)及[原始分拆表](../checks/residual_partition_results.txt)。[完整证明](../output/github/batched-read-once-dnf/docs/deadline.md)独立陈述了定义、首批代价引理、缺额递推、组合计数和最坏构造，补充[双向界复核的开放范围](round_cost_v2.md)。本页记录第二次推导的复算要点。相关主张属于手写推导及自审。

## 模型与结果

每个变量独立公平，项间不重用变量，查询成本一，批内不能提前停，每条路径至多 $n-k$ 轮且必须正确。$V$ 为逐位最优期望成本，$G_r$ 是相对 $V$ 的最坏比值。对 $n\ge2$，$\operatorname{OPT}_{n-1}=V+2^{1-n}$。对 $1\le k=o(\sqrt n)$，

$$
G_{n-k}(n)-1\sim n^{k-1}/(2^n(k-1)!).
$$

模型变化会改变结论。若允许批内逐位停，二位 AND 一轮的成本可为 $3/2$，本模型为 2。若把同一超额猜想到 $k=2$，四位单项 AND 与两个二位项的超额分别是 $5/8$ 和 $3/8$。两者仅用于否定统一精确超额，均满足渐近证明所用的上界。

## 检查要点

1. 首批选择两项时，只需免费给予进一步逐位反馈并强制前两位，第一位为一时另一项已经严格较长。若同项查两位，则第一位为零时可省一次。对单项要用 $1/2$ 的下界，不能依赖第二项存在。
2. 单位位数下降的分支始终存在。归一化 $D=2^{n-1}(\operatorname{OPT}_{n-k}-V)$ 后该分支乘数为 1，首个宽 $w$ 项在第一位失败会跳过 $w-1$ 位并带来乘数 $2^{w-1}$。缺额足够小时可直接截为零。
3. 以最优逐位次序逐项完成，末批前跳过多少位的向量能恢复整条未结束路径。末批只剩两位时必须保留精确的 $1/2$ 超额，才能得到主项系数。放大组合和后代入 $x=1/8$ 可证剩余规模至少 $12(k+1)$ 时严格强制单个位。故只需在小实例上调用分拆算法，总时间 $2^{O(\sqrt k)}\operatorname{poly}(n)$。
4. 渐近下界构造中的单文字前缀使 $V\to2$。指定二位项中的 $k-1$ 次提前失败，在抵达小规模尾部前结束计数，避免在小实例上假定单个位一定最优。具体误差使用 $k(k+\log n)/n=o(1)$。

## 复算

macOS 27.2.1，Darwin arm64，Python 3.14.6，Lean 4.36.0。下列命令假定 Lean 在命令路径中。结果见[精确比较](../checks/near_serial_results.txt)与[公理依赖](../output/github/batched-read-once-dnf/checks/axioms.txt)。

~~~sh
python3 -B checks/check_near_serial.py
lean -DwarningAsError=true lean/BatchedReadOnceDNFDeadline.lean
lean -DwarningAsError=true lean/BatchedReadOnceDNFLast.lean
~~~

[程序](../checks/check_near_serial.py)比较 270 个分拆、2,375 个预算，逐一重放首批。它复用了分拆求解器的小规模续作，故两种算法不完全独立。总位数至多 8 的分拆还有独立的逐比特决策树回归。额外等宽测试不用于推断渐近主项。最初把 $(2,2,2)$ 在 $k=3$ 时的缩放超额误记为 9，回归捕获后依据原表更正为 $32(4-111/32)=17$。

[末轮 Lean](../lean/BatchedReadOnceDNFLast.lean)直接证明无真证书时最后一批足够的充要条件，涵盖部分观测项。[缺额 Lean](../lean/BatchedReadOnceDNFDeadline.lean)仅核验给定分支假设后的缩放等式、代价下界、抽象归纳与缺额更新。完整的概率归纳、组合估计和算法复杂度未经形式化。检索限度见[文献复核](literature_v2.md)。
