# 如何复现和审查

[首页](../README.md) · [运行入口](../verify.py) · [保存的运行摘要](../checks/verification.txt) · [公理依赖](../checks/axioms.txt)

在仓库根目录运行。Python 3.10 及以上版本只用标准库。不要添加 `-O`，它会关闭断言。Lean 独立可选，版本由 [lean-toolchain](../lean-toolchain) 指定。

~~~sh
python3 demo.py 1 3 4 --rounds 8 --table
python3 verify.py
python3 verify.py --lean
~~~

最后一条一并运行所有 Python 和 Lean 检查。若 Lean 不在命令搜索路径中，可在 `--lean` 后传入 Lean 可执行文件的绝对路径。核验脚本不覆盖保存的输出。比较时去掉平台首行及运行秒数，保留计数、分数、所有数据行和最后一行的断言摘要。

## 三种证据各自回答什么

1. **手写证明**给出一般规模的推导。先读[模型和基准](model.md)，再看[目标成本](rounds.md)、[少轮数](cost.md)或[少给几轮](deadline.md)。这些推导尚未经过独立同行复核。
2. **有限计算**检查给定范围内的解、动作、转移概率和若干信息量等式。它能发现反例，但有限实例不能单独推出渐近阶。
3. **Lean**检查下面列出的精确定义和引理。主定理、完整策略的概率空间、相对熵推导、复杂度和渐近合成仍由数学证明承担。

## Python 核验范围

| 入口 | 覆盖范围与比较方法 | 记录 |
| --- | --- | --- |
| [单项投影](../checks/check_observations.py) | 宽度 1 至 12，指定深度从零到全宽，共 90 例。直接枚举投影分布并检查卡方散度和总变差 | [摘要](../checks/verification.txt) |
| [逐位 Bellman](../checks/check_batched_bellman.py) | 总位数 1 至 8 的 66 个分拆、187,374 个部分赋值。枚举补全和单比特翻转核查证书与末轮必要性，做 254 次限制与不限制全查前缀的比较 | [明细](../checks/batched_bellman_results.txt) |
| [分拆动态规划](../checks/check_residual_partition_dp.py) | 同一批 66 个分拆，416 个轮数最优值对照逐位状态树，2,801 个分组转移对照批内逐赋值枚举，9,371 次相邻逆序交换 | [明细](../checks/residual_partition_results.txt) |
| [两轮堆扫描](../checks/check_two_round_sweep.py) | 与前缀枚举和二分深度比较，含总位数至多 20 的 2,713 个分拆、42 个等宽和 200 个固定种子的混合实例 | [摘要](../checks/verification.txt)和[小规模最坏比值](../checks/two_round_frontier_results.txt) |
| [停止记录](../checks/check_stopped_transcripts.py) | 66 个分拆，两种确定性策略，103,096 次停止判定、15,882 次记录概率比、2,590 组相对熵恒等式与上界、17,345 次晚触及项费用比较 | [计数](../checks/stopped_transcript_results.txt) |
| [接近逐位的算法](../checks/check_near_serial.py) | 2 至 12 位的全部 270 个分拆，2,375 组最优值与分拆算法比较，并重放每组首批，检查少一轮增量及组合上界 | [计数和较大实例](../checks/near_serial_results.txt) |

逐位状态树允许任意未测位子集，独立于残宽排序。分拆算法和接近逐位的算法共享尾部求解器，后两者的比较主要检查何时能跳过通用搜索。重放首批时直接枚举其所有答案，再以分拆算法评估续作。不同首批可能费用相同，所以不强制它们的动作向量相等。保存的分拆表最后一列是剩余宽度，示例程序显示的是已查深度。

停止记录的两种策略中有一种允许继续查已死项。每个实例枚举所有赋值，尝试六组门槛与轮数并跳过无效区间。将有理数对数拆成各质数对数的有理系数，按唯一分解精确比较相对熵的两种表达式。再以有理数比较卡方散度和上界，避免浮点对数。该检查没有穷举所有自适应策略。

较大等宽实例分别为 $(n,k)=(256,4),(1024,6),(4096,8)$，$k$ 是缺少的轮数。程序计算缩放后的超额并检查解析上下界。最大交给通用搜索的规模依次为 8、12、16 位。这里没有用逐位状态树再次求解大实例。

## Lean 4.36.0

每个文件只引入 `Std`。验证器逐一运行 `lean -DwarningAsError=true`，比对全部 18 条 `#print axioms` 输出，并在出现 `sorryAx` 时失败。当前依赖仅涉及 `propext`、`Classical.choice` 和 `Quot.sound` 的子集。

| 文件 | 已检查内容 |
| --- | --- |
| [证书](../lean/BatchedReadOnceDNF.lean) | 真、假证书的充要条件，未触及项的末批必要性，二幂弦界 |
| [完整末批条件](../lean/BatchedReadOnceDNFLast.lean) | 没有真证书时，末批答案能区分所有不同输出的补全，当且仅当它包含每个活项的全部未知位 |
| [前缀交换](../lean/BatchedReadOnceDNFExchange.lean) | 续作成本差值分解及给定限制不等式时的非增性 |
| [残宽交换](../lean/BatchedReadOnceDNFResidualExchange.lean) | 双项存活成本差、缩放次序和交换非增性。限制不等式的概率模拟见[手写论证](algorithms.md) |
| [费用区间](../lean/BatchedReadOnceDNFWindows.lean) | 自然数批深列表的公平总工作量与假输入总工作量关系，二幂半开区间重叠数上界 |
| [少给几轮](../lean/BatchedReadOnceDNFDeadline.lean) | 给定分支关系后的费用缩放、成对查询的条件损失、少一轮的抽象归纳和缺额更新。决策树满足前提的论证见[数学证明](deadline.md) |

本次记录环境为 macOS 27.2.1、Darwin arm64、Python 3.14.6 和 Lean 4.36.0。核验中最耗时的是逐位决策树和分拆动态规划。不同机器的秒数不作为正确性条件。
