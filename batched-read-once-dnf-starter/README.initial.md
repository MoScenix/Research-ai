# 随机只读一次 DNF 的并行查询成本

论文工作题目为 *The Round–Cost Tradeoff for Stochastic Read-Once DNF Evaluation*。这是一个可独立交接的科研初始包。投稿定位为 SODA（CCF A），当前阶段是主定理草稿复核和独立查重。 [CCF 理论计算机科学目录](https://www.ccf.org.cn/Academic_Evaluation/TCS/)

## 研究问题

给定一个由互不共享变量的非空合取项组成的 DNF，所有比特相互独立并以相等概率取 0 或 1。查询一位成本为 1。每轮一次选择一批比特，统一收到答案，支付整批成本。策略可以用前几轮答案决定下一批，并须在每种赋值上正确。比较至多 $r$ 轮策略与逐比特反馈策略的最优期望成本。

对每个固定 $r\ge 2$，待复核的主定理称，两类策略的最优期望成本之比在 $n$ 位公式上的最坏值为 $\Theta_r(n^{1/r}(\log n)^{1-1/r})$。两轮时为 $\Theta(\sqrt{n\log n})$。证明草稿包含几何前缀策略以及依赖条件分布比较的分层下界。

## 文件与证据状态

| 文件 | 内容 |
| --- | --- |
| [NEXT_TASK.md](NEXT_TASK.md) | 给理论复核、文献查重和计算核验 Agent 的可独立派发任务 |
| [PROOF_DRAFT.md](PROOF_DRAFT.md) | 主定理的手写上下界，重点核查跨轮耦合与预算转移 |
| [LITERATURE.md](LITERATURE.md) | 已查证文献、模型差异和独立查重入口 |
| [Lean 证明](lean/BatchedReadOnceDNF.lean) | 证实 0/1 的充要条件、末轮查询必要性、二幂弦界四条已检查的引理 |
| [Python 核验](checks/check_observations.py) | 对 90 个小规模情形精确重算单项观测的散度 |
| [原始检查输出](checks/verification.txt) | 本包内的复现记录 |

主定理的概率乘积、跨轮耦合与上下界合成目前是手写推导。现有文献检索为初步结论。小规模计算覆盖单项观测，主定理的复核以一般证明为准。

## 复现

从本包根目录执行。Python 脚本使用标准库。Lean 固定为 4.36.0，只有标准库依赖。未安装 Lean 的环境可先运行 Python 检查。

```sh
python3 checks/check_observations.py
lean -DwarningAsError=true lean/BatchedReadOnceDNF.lean
```

如果 Lean 单独安装在其他路径，将命令中的 `lean` 替换成对应可执行文件。项目工具链与独立 Lean 检查采用同一份证明源，仓库内维护路径为 `research/lean/Parallel/BatchedReadOnceDNF.lean`。
