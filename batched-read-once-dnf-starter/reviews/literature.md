# 独立查重与 SODA 投稿定位

检索截至 2026-12-13（上海时间）。本文比较的是给定只读一次 DNF、独立公平比特、每位成本 1、任意赋值零错误的模型。策略用前几轮观测选一批比特，到轮末获得整批答案并支付整批成本。轮数 $r$ 是逐路径上限，目标是按输入分布取期望查询数，比较充分自适应最优策略。待查重结论是对每个固定 $r\ge2$，在 $n$ 个变量上的最大比率为 $\Theta_r(n^{1/r}(\log n)^{1-1/r})$。基线保持在 [LITERATURE.md](../LITERATURE.md) 和 [PROOF_DRAFT.md](../PROOF_DRAFT.md)。

## 一手文献与结论边界

| 文献和核对位置 | 成本、反馈、正确性和分布 | 已覆盖范围及对本文的影响 |
| --- | --- | --- |
| Hellerstein、Kletenik、Liu、Witter，*Adaptivity Gaps for the Stochastic Boolean Function Evaluation Problem*，§1、§2.1、Theorems 2.1–2.2、Algorithm 1。 [arXiv v1 全文](https://arxiv.org/html/2208.03810v1#S2.SS1) | 确定给定公式的值，按独立 Bernoulli 乘积分布取期望查询成本。§2.1 固定单位成本、公平比特，固定顺序策略逐位接收答案并在得到证书时停止付费。 | 对相同公式类给出固定排列与充分自适应最优的 $\Theta(\log n)$ 差距。其上界通过下节的排列分批引理就可推出本文上界。其下界适用于固定排列，无法直接约束反馈后选集的策略。 |
| Boros、Ünlüyurt，*Sequential Testing of Series-Parallel Systems of Small Depth*，DIMACS TR 99-24 摘要及印刷章 pp. 39–74。对顺序规则的书面复述见 HKLW §2。 [DIMACS 摘要](https://archive.dimacs.rutgers.edu/TechnicalReports/abstracts/1999/99-24.html) · [HKLW §2](https://arxiv.org/html/2208.03810v1#S2) | 独立 Bernoulli 组件和查询费，确定系统状态，最小期望测试费，逐位反馈。 | 深度二串并联系统的精确顺序最优已知。按 $C(T)/P(T)$ 递增测试各项，公平单位成本时等于按项宽递增。此规则是本文比较基线。DIMACS 页面核对到摘要，具体排序规则以 HKLW 的全文表述交叉校验。 |
| Agnetis、Hermans、Leus、Rostami，*Time-critical testing and search problems*，EJOR 296(2), 440–452，2022。预印本 §3 式 (1)，pp. 4–5，§5 Corollary 1，§6 式 (8) 和 Appendix A。 [预印本全文](https://arxiv.org/pdf/2101.05473#page=4) · [期刊原文页](https://doi.org/10.1016/j.ejor.2021.03.038) | 确定串联系统是否工作，独立 Bernoulli 成功率，任意整数测试费。每时间片在至多 $m$ 台设备上一起做单位时长测试，整片付费，片后获结果，最多 $T$ 片。 | 取 $m=n,T=r,p_j=1/2,c_j=1$ 精确得到本文单项 AND 特例。二时间片有伪多项式 DP 和 FPTAS，另有一般费用和概率的 NP 完全性结果。它的唯一继续分支允许静态批次分区表示最优策略，多项 DNF 可在多个不同记录下继续。 |
| Tan、Xu、Nagarajan，*A General Framework for Sequential Batch-Testing*，预印本 §1、Theorem 1.1、§§2–3，pp. 2–8，2025 期刊版。 [作者公开全文](https://optimization-online.org/wp-content/uploads/2024/06/sequential_batch_testing.pdf) · [期刊原文页](https://www.sciencedirect.com/science/article/pii/S0167637725001099) | 确定给定函数值，独立 Bernoulli，批内所有组件测试费再加固定启动费 $\beta$。每次根据此前各批观测选集合，也定义了预定批次分区策略。期望成本含启动费，路径轮数不限。 | 用线性顺序和取决于 $\beta$ 的等宽费用区间产生批次。定理从顺序排列的 $\rho$-近似得到含启动费的预定批次策略。一般转换与本文的几何前缀设计同属固定排列分批，但定理的目标及基准随 $\beta$ 改变。 |
| Yang、Hermans、Zufferey、Leus，*Sequential testing in batches with resource constraints*，2024 在线版，摘要与结构说明 §§2–7。 [期刊作者摘要](https://www.sciencedirect.com/science/article/abs/pii/S0957417424017251) | 独立组件，测试可并行分批，串联系统要确定状态。每批支付固定启动费和各测试费，设备限制通过每批可再生资源容量建模。 | 是 Agnetis 等作者的相关后续分支。以混合整数模型、DP 和启发式求实例策略，确认的是批容量约束与启动费。可访问版本覆盖摘要和章节说明。 |
| Agarwal、Assadi、Khanna，*Stochastic Submodular Cover with Limited Adaptivity*，SODA 2019, pp. 323–342。预印本 Remark 1.1（PDF p. 3），§5 Theorem 3，§6 Theorem 4（PDF p. 24）。 [预印本](https://arxiv.org/pdf/1810.13351#page=3) · [SODA](https://epubs.siam.org/doi/10.1137/1.9781611975482.21) | 独立随机集合，单项可有许多输出，期望成本是已抽取集合的总费；主模型每轮依序查询到阈值。Remark 1.1 定义整批付费的 set framework，并在相同硬轮数下允许小概率未覆盖。 | 给出以目标值 $Q$ 为参数的近紧上下界。Theorem 4 的集合覆盖下界用 edifice，单个随机集合能以大量结果标记应继续的不同分支。它是不同查询原语下的轮次障碍，末轮零错误问题在 Remark 1.1 已有讨论。 |
| Ghuge、Gupta、Nagarajan，*The Power of Adaptivity for Stochastic Submodular Cover*，ICML 2021 pp. 3702–3712，长版 Theorems 1.1、1.3、1.5、§7、Appendix A（PDF pp. 38–40）。 [长版](https://arxiv.org/pdf/2106.16115#page=38) · [ICML](https://proceedings.mlr.press/v139/ghuge21a.html) | 正文每轮固定一份排列、逐项付费、达阈值停。独立物品情形按目标 $Q$ 参数化，相关情形按情景支持数 $s$ 参数化。Appendix A 的 set-based 模型用已观察结果更新整批集合，付全批成本。 | Appendix A 开头已经给出固定轮数、概率一覆盖的指数差距，其物品费用按 $2^i$ 增长且末项确定覆盖。Theorems A.1、A.2 的 set-based 上界允许覆盖失败概率。§7 的相关下界使用唯一有效物品和递归地址信息，依赖相关性。 |
| Deshpande、Hellerstein、Kletenik，*Approximation Algorithms for Stochastic Boolean Function Evaluation and Stochastic Submodular Set Cover*，SODA 2014 §4.2, Theorem 4.2（p. 1458，预印本 Theorem 2）。 [会议版](https://www.cs.umd.edu/projects/reucaar/approx.pdf#page=6) · [预印本](https://arxiv.org/pdf/1303.0726#page=9) | 给定乘积分布和位查询费用，逐位反馈，零错误判值。证书可通过在部分赋值上达目标 $Q$ 的整数单调次模效用来编码。 | 证明 $\bigvee_{i=1}^{n/2}(x_i\land x_{n/2+i})$ 的这种 $Q$ 至少为 $2^{n/2}$，适用于表示选择范围内的任一整数证书效用。结合上面两项覆盖结果时，扁平编码的参数依赖无法导出本文的多项式锐界。 |
| Esfandiari、Karbasi、Mirrokni，*Adaptivity in Adaptive Submodularity*，长版 §§2、6，Theorems 10–11（PDF p. 14）。 [原文](https://arxiv.org/pdf/1911.03620#page=14) | 以批次反馈查询随机结果，收益满足自适应次模性，平均费用与达到覆盖目标相关。对硬截断策略给高概率完全覆盖。 | 给出 $O(\log n\log(Qn/\eta))$ 批次的近似覆盖，其中 $\eta$ 是距目标的最小正差门槛，且截断后容许 $1/n$ 失败。广义效用模型和这一轮数范围留下固定常数轮、零错误、DNF 比率。 |
| Li、Fu、Shi、Yao，*Sharp Two-Round Adaptivity and Round Hierarchies for Semantic Regular Expressions*，2026 预印本 §§2、4–5，Theorems 7、9，尤其第 5 节式 (4) 和 Theorem 9（PDF p. 11）。 [原文](https://arxiv.org/pdf/2607.22799#page=11) | 给定表达式及词，外部 oracle 键是未知布尔量。精确部分允许前轮结果决定后轮整批，按最坏 oracle 赋值计单位查询数。随机结果按逐点给定误差、最坏期望成本衡量。 | 精确确定性有 $\Theta(R E^{1/R})$ 的轮次层级，例子是带 guard 的递归指针树。通用单调 DNF 编译会复用 guard，且其下界采取入口方向的相关承诺。该编译可表达同一布尔函数，查询度量仍需另行证明才能转到平方根对数型的公平乘积分布结论。 |
| Ünlüyurt，*Sequential Testing Problem: A Follow-Up Review*，§3.3、§4.1、§4.4 和参考文献 [6]、[10]、[27]、[75]。 [长版](https://arxiv.org/pdf/2511.15742) · [期刊](https://doi.org/10.1016/j.dam.2025.07.039) | 综述按测试函数、独立或相关先验、成本度量、反馈策略归类。§3.3 的 two-level series-parallel 对应本文公式类。 | 追查 Boros–Ünlüyurt、Daldal 等启动费工作和 Agnetis 等硬期限工作。覆盖了相邻命名传统，综述本身未陈述本文的固定轮数锐界。 |

查阅的近年同领域论文还包括以下三项。Hellerstein、Plank、Schewior 的 SODA 2026 *Approximating Matroid Basis Testing for Partition Matroids using Budget-In-Expectation*（长版 Theorem 1、§3 p. 15）给出乘积分布和测试费用下的零错误充分自适应常数近似；算法分析中的期望预算用于找证书。Nielsen 等的 *Non-Adaptive Evaluation of k-of-n Functions: Tight Gap and a Unit-Cost PTAS*（APPROX 2025，§1）使用固定逐位排列到证书时停。Peng、Yang 的 *Feedback Rounds and Query Costs in Sparse Product Pure Exploration*（2026-11-24 预印本，§1、Theorem 1）使用硬批数，但每个查询返回带噪聚合值，目标是最坏情形近似最优选择和允许失败的恢复。 [拟阵基测试长版](https://arxiv.org/pdf/2601.06723#page=15) · [SODA 版本](https://epubs.siam.org/doi/10.1137/1.9781611978971.94) · [阈值函数论文](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.APPROX/RANDOM.2025.26) · [稀疏探索论文](https://arxiv.org/pdf/2611.33245)

## 能够推出哪些结论

### 固定排列上界推出全类的批次上界

这是该轮自行整理的手写推导。任意已知顺序的零错误排列策略，令 $T$ 为它找到第一个证书时的前缀长度。取 $1\le L\le n$ 且 $L\ge\mathbb E T$，设 $a=(n/L)^{1/r}$。第 $j$ 批固定查到前缀 $\min(n,\lceil La^j\rceil)$，证书出现时停止。第一批即停时成本 $\le La+1$。第 $j>1$ 批才停时，$T>\lceil La^{j-1}\rceil$，成本 $\le aT+1$。于是

$$
\operatorname{OPT}_{r}(f)\le 2aL+1\le 3n^{1/r}L^{1-1/r}.
$$

零错误从末批查到 $n$ 保证。取 HKLW Theorem 2.1 给出的排列，并用 $L=\min\{n,c\log(2n)\operatorname{OPT}_{\mathrm{seq}}(f)\}$，得到

$$
\frac{\operatorname{OPT}_{r}(f)}{\operatorname{OPT}_{\mathrm{seq}}(f)}
\le
3 c^{1-1/r}
\left(\frac{n}{\operatorname{OPT}_{\mathrm{seq}}(f)}\right)^{1/r}
\log(2n)^{1-1/r}.
$$

此上界中的常数可独立于 $r$。项目 [证明草稿上界](../PROOF_DRAFT.md#上界) 另给了一项级直接构造。上界的文献关联主要来自 HKLW 排列和费用按前缀取整的比较，本文投稿时可据此把原创性重点落在匹配下界和反馈选集的结构上。 [HKLW §2.1](https://arxiv.org/html/2208.03810v1#S2.SS1) · [Tan 等 §2](https://optimization-online.org/wp-content/uploads/2024/06/sequential_batch_testing.pdf#page=5)

### 硬期限与批次启动费的比法

对单项 AND，证书出现前唯一可继续的结果是此前全 1，且每位在全 1 路径上必查。因此策略恰表示为至多 $r$ 批的预先分区。设批次为 $B_t$，公平单位成本下其期望为 $\sum_t |B_t|2^{-\sum_{j<t}|B_j|}$。这就是 Agnetis 等 §3 式 (1) 在参数 $m=n,T=r,p_j=1/2,c_j=1$ 下的值。交换 0 和 1 得纯单文字 OR。多项 DNF 的继续条件可保留或删除不同项，预先分区的结构只覆盖上述特例。 [Agnetis 等 §3](https://arxiv.org/pdf/2101.05473#page=4)

启动费仅给出一个松的拉格朗日下界。若 $F(\beta)=\inf_\pi(\mathbb E Q_\pi+\beta\mathbb E R_\pi)$，其中 $Q_\pi$ 为查询数、$R_\pi$ 为轮数，那么 $F(\beta)-\beta r\le\operatorname{OPT}_r$。三变量 AND、$r=2$ 已有严格差距。两批精确最优成本是 $\min_{a=0,1,2,3}\{a+2^{-a}(3-a)\}=2$。逐位策略 $\mathbb E Q=\mathbb E R=7/4$，故 $F(\beta)-2\beta\le7/4-\beta/4$，而 $F(0)=7/4$。因此即便精确求出所有启动费下的最优值，这个转换也只给 $7/4$。 [Tan 等 §1](https://optimization-online.org/wp-content/uploads/2024/06/sequential_batch_testing.pdf#page=2)

### 覆盖模型与零错误判值

在同一问题和分布上，set-based 策略可模拟为选择某个排列后查询固定长度的前缀。反方向有轮内付费扩大的问题。因此排列模型的上界需要额外转换，排列模型中同一输入类的下界可用于整批模型。AAK 的下界对象允许多值随机集合，GGN Theorem 1.5 的下界对象带有相关地址信息。将 $n$ 公平比特直接展开为相关情景时，支持数是 $s=2^n$。采用独立物品的证书效用时， Deshpande 等对宽度二的公式给出 $Q\ge 2^{n/2}$。两代入均无法恢复目标函数中的变量数依赖。把高概率覆盖改为在失败时读取余变量能保证正确，代价是再用一批或提前将补救查询纳入固定轮预算。后一选择正涉及本文要界定的整批费用。 [AAK Remark 1.1 与 §6](https://arxiv.org/pdf/1810.13351) · [GGN §7、Appendix A](https://arxiv.org/pdf/2106.16115#page=38) · [Deshpande 等 Theorem 4.2](https://www.cs.umd.edu/projects/reucaar/approx.pdf#page=6)

## 两轮精确算法和交换引理的独立查重

[两轮精确算法](two_round_exact.md) 的结构结论讨论一个状态的一批查询。可取一个最优批次，使本轮查完的项构成按剩余宽度排序的前缀，同时容许对其他项进行部分查询。交换保持批次大小和部分项的剩余宽度，利用任意剩余轮数下的限制模拟比较续作值。两轮时可以枚举这个前缀并分解后缀项的代价，各项深度独立最小化。重新检索了“read-once DNF + two rounds + batch + exact”“series-parallel + two time slots + dynamic program”和“sequential testing + adjacent interchange + batch”等组合，并对照了下列原文。

- Boros–Ünlüyurt 的已知结果按 $C(T)/P(T)$ 逐项测试。HKLW §2 复述其完整处理每个被访问项的逐位策略，Lemma 3 的交换则针对另一类树上的逐位固定 leaf-last 排列。它们的交换都重排先后次序，本文要保持的是同一批次的总查询数，并允许更早看到短项已真和长项仅部分已查。 [DIMACS 摘要](https://archive.dimacs.rutgers.edu/TechnicalReports/abstracts/1999/99-24.html) · [HKLW §§2–3](https://arxiv.org/html/2208.03810v1#S2)
- Agnetis 等预印本 §4 Lemma 2 确实也使用成对交换。它根据 $c(S)/(1-\prod_{i\in S}p_i)$ 重排串联系统上预先形成的整批 $S$，每批内有哪些变量维持原样。§6 的两时间片 DP 最小化第一批所测组件成功率的乘积，其第二批为第一批的固定补集，属于单 AND 的精确特例。 [Agnetis 等 §4 Lemma 2](https://arxiv.org/pdf/2101.05473#page=6) · [§6](https://arxiv.org/pdf/2101.05473#page=10)
- Tan 等 §6.2 的精确自适应 DP 枚举所有批次候选，对带启动费的 score classification 使用已测集合和成功数作为状态，精细复杂度为 $O(n^2 3^n)$。Theorem 1.1 的排列转换提供近似结果。两者均未给出这里按残余宽度选全查项的结构，也未得到同模两轮多项式算法。 [Tan 等 §6.2](https://optimization-online.org/wp-content/uploads/2024/06/sequential_batch_testing.pdf#page=12)
- “Bayesian sequential estimation of the reliability of a parallel-series system”等命中分配试验以估计总体组件可靠率，损失是系统可靠率估计误差。该类多阶段分配结果没有这里针对单个未知赋值的证书约束。 [示例原文](https://arxiv.org/pdf/1204.0549#page=1)

本轮核查未找到保持相同函数类、成本和硬轮预算的前缀正规形或精确算法先例。最接近的技术先例是 Agnetis 等的相邻批次交换。最接近的输入模型先例是 Boros–Ünlüyurt/HKLW 的充分自适应项序。合理的新颖性表述应具体到**同一批次内的全查项前缀结构及由此得到的精确算法**。

[等宽族推导](tribes_batches.md) 对固定排列部分沿用 HKLW Appendix 0.A 对假输出条件化的基本思路，并给出等宽平衡参数下的明确规模。比较中反馈后重选批次的界来自单项硬轮数递推和证书限制模拟。 [HKLW Appendix 0.A](https://arxiv.org/html/2208.03810v1#A1)

## 投稿判断与检索覆盖

已核对来源中，HKLW 覆盖同一函数和输入模型的逐位排列端点，Agnetis 等覆盖相同反馈与硬期限的单项 AND 和 OR，AAK/GGN 覆盖一般随机集合上的轮次层级，Tan 等覆盖本文以外的批次启动费目标。未找到在全类上推出所述固定 $r$ 锐界的定理或保持公平、单位成本及原始变量规模的归约。这个结论是有范围的查重判断。论文正文可以声明本文下界同时容许任意反馈选集、要求逐赋值正确，并给出将多值、相关及带权结果投影到同一模型时缺失的条件。

CCF 第七版目录于 2026 年 3 月正式发布，理论方向列 SODA 为 A。SODA 2027 官方择稿侧重算法的设计、使用或分析取得新洞见，头十页需要呈现结果并讲清技术，征稿截止为 2026-07-09。本回执按 SODA 长文定位做判断，后续年份需使用当届官方 CFP。拟阵基测试是近期可核实的同领域先例。对本文，锐下界和可检查的跨轮观测论证是最贴近择稿标准的贡献。 [CCF 第七版发布页](https://www.ccf.org.cn/Academic_Evaluation/By_category/) · [CCF SODA 目录页](https://www.ccf.org.cn/Academic_Evaluation/TCS/zgjsjxhtjgjxshy/al/2019-05-14/665218.shtml) · [2026 目录存档第 41 页](https://research.dhu.edu.cn/_upload/article/files/5e/0e/87bb88d44356808b62989153ecce/29f399a0-017d-4b46-9ed4-bc291791977b.pdf#page=41) · [SIAM SODA27 CFP](https://www.siam.org/conferences-events/siam-conferences/soda27/submissions/)

检索使用 Web 搜索、学术搜索、arXiv 和出版社原文，回查上述论文引用与综述中的条目，另按题名查询近期工作。实际关键词组合包括以下各组。

- `batched stochastic boolean function evaluation`、`read once DNF`、`limited adaptivity`、`set-based`、`zero-error`
- `time-critical testing`、`round-constrained sequential testing`、`fixed number of batches`、`parallel testing` 和 `series-parallel`
- `two-level series-parallel reliability`、`two time slots`、`deadline`、`batch-testing with resource constraints`
- `parallel decision tree`、`average-case`、`uniform`、`round hierarchy`、`tribes`

查重未覆盖无可访问正文的会议摘要、仅在付费全文中的术语、全部引文索引的前向引文网络、非英语旧运筹会议录和未公开手稿。近期刊录与个别出版社全文可用性不同，表中标明只核对摘要的项目。文献命中与同行判断不能替代 [独立理论复核](theory.md)。
