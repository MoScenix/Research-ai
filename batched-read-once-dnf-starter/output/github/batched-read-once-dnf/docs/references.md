# 相关工作与模型差异

[首页](../README.md) · [模型](model.md) · [变体](extensions.md)

检索记录截至 2026 年 12 月 13 日。比较时逐项核对反馈时机、计费、输入分布和正确性。编号及页码以链接所示版本为准。以下八项提供了可复用的已知结论、技术先例或邻近模型。

## 逐位最优与固定排列

- **Boros 与 Ünlüyurt**，[Sequential Testing of Series-Parallel Systems of Small Depth](https://doi.org/10.1007/978-1-4615-4567-5_3)，2000，pp. 39–73。另见 [DIMACS 99-24 摘要](https://archive.dimacs.rutgers.edu/TechnicalReports/abstracts/1999/99-24.html)。逐位测试允许每次看到答案后再选变量。下条第 2 节明确转述了两层系统的最优规则。这里通过该转述核对公式，未逐页复核原章节。
- **Hellerstein、Kletenik、Liu 与 Witter**，[Adaptivity Gaps for the Stochastic Boolean Function Evaluation Problem](https://arxiv.org/pdf/2208.03810v1#page=4)，第 2 节 p. 4，第 2.1 节 Theorems 1–2 p. 5。独立测试中，项内按费用除以失败概率排序，项间按平均费用除以成功概率排序。单位费用、均匀分布下，固定排列允许一出现证书就停止，其相对逐位最优的最坏差距是 $\Theta(\log n)$。下界按文中构造理解为存在一个困难族。这里借用了截断宽项与全假条件化的想法。固定排列可以在一批中途停，而本项目可根据整批答案重新选择后续测试。

## 硬期限、启动费和几何平移

- **Agnetis、Hermans、Leus 与 Rostami**，[Time-critical Testing and Search Problems](https://arxiv.org/pdf/2101.05473#page=4)，第 3 节式 (1)，pp. 4–5，[出版版本](https://doi.org/10.1016/j.ejor.2021.03.038)。独立组件可分时段并行测试，整批收费，出现失败即结束串联系统测试。取容量不受限、单位费用和公平概率后，式 (1) 就是[单项 AND 的期限成本](rounds.md)。多项 DNF 还要决定何时放弃某些项、何时转去新的项。
- **Tan、Xu 与 Nagarajan**，[A General Framework for Sequential Batch-Testing](https://optimization-online.org/wp-content/uploads/2024/06/sequential_batch_testing.pdf#page=3)，2024 年 6 月 21 日预印本 Theorem 1.1，p. 3，[出版版本](https://doi.org/10.1016/j.orl.2025.107348)。独立组件，整批收费，目标是期望查询费加每批启动费。其一般转换从逐位固定顺序近似得到有启动费的分批近似。启动费不强制每条路径都遵守最大批数。
- **Chrobak、Kenyon、Noga 与 Young**，[Incremental Medians via Online Bidding](https://doi.org/10.1007/s00453-007-9005-x)，Theorem 1(b) 的证明 p. 462。在线竞价针对未知阈值，用随机平移的几何出价获得期望竞争比 $e$。本项目的[有限平移](cost.md)同时约束批数和末端位置，目标是固定输入分布下的期望查询成本。

**启动费的反例。** 公平三位 AND 的两轮最优成本为 2。逐位测试期望费用及期望轮数都等于 $7/4$。若每批收 $\lambda\ge0$，则含启动费的最优值减去 $2\lambda$ 至多为 $7/4-\lambda/4$，始终小于 2。直接用价格对偶无法精确恢复这个硬期限的最优值。

## 随机次模覆盖

- **Agarwal、Assadi 与 Khanna**，[Stochastic Submodular Cover with Limited Adaptivity](https://arxiv.org/pdf/1810.13351#page=3)，Remark 1.1，p. 3。主要模型允许在一轮内按排列逐个测试并按阈值停止，讨论整批查询版本时允许高概率覆盖。整批策略即使失败概率很低，也仍需处理失败时的额外费用与剩余轮数。
- **Ghuge、Gupta 与 Nagarajan**，[The Power of Adaptivity for Stochastic Submodular Cover](https://arxiv.org/pdf/2106.16115#page=38)，附录 A 的例子和 Theorem A.1，p. 38。整批查询可依前面结果选集。概率一覆盖的例子用指数增长的单件费用，最后一个组件保证成功。一般转换允许正的失败概率。这两处假设都影响与本问题的比较。
- **Deshpande、Hellerstein 与 Kletenik**，[Approximation Algorithms for Stochastic Boolean Function Evaluation and Stochastic Submodular Set Cover](https://doi.org/10.1137/1.9781611973402.107)，Theorem 4.2，p. 1458。即使是不相交的二位项，目标值也可能至少为 $2^{n/2}$。这限制了直接把依赖目标值的覆盖界改写成依赖位数的界。该结论没有排除其他归约。

## 检索边界

题名筛查覆盖随机布尔求值、有限轮次模覆盖、带期限的串并联系统和有界次数竞价。上列来源中没有核实到同时覆盖本项目全部模型条件及所述轮数结论的结果。早期可靠性理论、其他术语下的并行决策树、未索引资料和新版本仍可能包含等价结论。最后几轮的精确超额与参数化算法也尚未做穷尽式专项查重。这里的判断仅限于列出的材料。
