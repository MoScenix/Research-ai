# 已核对文献与检索入口

以下为 2026-12-13 初筛时核对的一手来源。独立查重的回执要求见 [首轮任务](NEXT_TASK.md)。

- Hellerstein、Kletenik、Liu 和 Witter §2.1 在相同公式类中证明了固定排列、逐条查询、证书出现时立即停下的差距为 $\Theta(\log n)$。这里的批次一经发出就全额付费，停点只能位于轮末。上界借用其截断长项的思路并分析几何批次。 [原文 §1、§2](https://arxiv.org/html/2208.03810v1)
- Agarwal、Assadi 和 Khanna 在 SODA 2019 研究有限轮随机次模覆盖，轮内按排列查询，到达阈值即停。Ghuge、Gupta 和 Nagarajan 在 ICML 2021 也分析了整批付费的 set-based 模型，相关保证依赖覆盖目标值并允许覆盖失败概率。把 DNF 扁平写入现有的次模目标值框架可能引入指数级的目标值，即使每一项仅有两个变量。 [SODA 2019](https://epubs.siam.org/doi/abs/10.1137/1.9781611975482.21) · [ICML 2021 全文 §1](https://arxiv.org/pdf/2106.16115) · [Deshpande 等，Theorem 4.2](https://arxiv.org/abs/1303.0726)
- Tan、Xu 和 Nagarajan 的分批测试模型对每批收取固定启动费，按启动费与查询费总和评估。本文中轮数是硬约束。Li 等也研究硬轮数限制和匹配上下界，研究对象为语义正则表达式，成本按最坏赋值取值。 [Tan 等，2025](https://www.sciencedirect.com/science/article/pii/S0167637725001099) · [Li 等，2026，§2、§8](https://arxiv.org/pdf/2607.22799)
- Ünlüyurt 的 2025 综述在只读一次函数部分讨论完全自适应和固定排列，也收录了带批次启动费的测试。该综述用于追查经典串并联系统与分批测试在运筹学中的题源。 [Ünlüyurt，2025](https://arxiv.org/pdf/2511.15742)
- SODA 2026 的拟阵基测试论文提供同领域投稿参照，目标是完全自适应的常数近似，问题和性能指标与本稿不同。本次考察了 `stochastic Boolean function evaluation`、`read-once DNF` 与 `batched`、`parallel`、`limited adaptivity`、`set-based` 的组合，并核对了以上近邻工作中的模型与定理。已核对来源里未找到上面这一固定轮数的同模结论。尚需独立查重和审读早期轮次的耦合论证。 [SODA 2026](https://epubs.siam.org/doi/10.1137/1.9781611978971.94)

## 优先检索

- 理论计算机科学使用 `stochastic Boolean function evaluation`、`set-based adaptivity` 和 `zero error batched query`。
- 运筹学使用 `parallel testing of series-parallel systems`、`deadline-constrained sequential testing` 和 `fixed number of batches`。
- 对每个命中先核对轮内能否提前停、轮数是硬限制还是启动费、是否按最坏赋值计量，以及相对于哪一种基线。
