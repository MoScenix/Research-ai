# 最短路稳定性的相关工作与原创性判断

截至 2026 年 12 月 4 日，本轮核对的一手文献中，尚未找到共享乘性扰动下两边组与三边组的完整复杂性分界。这里固定一条名义最短路，同组共享乘数，不同组独立，在给定半径下判定竞争路能否追平或击败它。本稿给出**含环有向图上的两边组算法、树宽二上与条件下界匹配的二次指数，以及两边和三边之间的复杂性分界**。

## 与已知问题的关系

**稳定性半径和全称最优性已有先例。** Chakravarti 与 Wagelmans 研究已知解在同时改变目标系数时保持最优的半径。Kasperski 与 Zieliński 讨论区间权下给定解的必然最优性与最大遗憾。这里固定参考路，并让同组边共用一个乘数。改变一个组变量会同时影响多条边，组的规模是复杂性参数。 [Chakravarti 与 Wagelmans，1998](https://pure.eur.nl/en/publications/calculation-of-stability-radii-for-combinatorial-optimization-pro/) · [Kasperski 与 Zieliński 原文](https://ki.pwr.edu.pl/zielinski/publications/papers/ejor5.pdf)

**成对折扣是三边组下界最接近的先例。** Goldberg 与 McCabe 的定理 1 已证明折扣最短路在单位边权、每组至多两条候选边的情形下是 NP-hard。两边同时选中时产生一次固定折扣。该构造由串联的并联部件组成，每个源汇路径边数相同。对各部件统一向前定向可保持候选路径的选择。论文也给出了将平行重边等长细分为简单图的办法。 [Goldberg 与 McCabe，CIAC 2013，定理 1 与第 6 节](https://www.cs.ox.ac.uk/people/paul.goldberg/papers/CIAC13-gm.pdf)

两种代价的联系可以直接算出。对上述等长折扣路径实例的每个组，在一条新参考直链上再放一条同组单位边。设所有原候选路长 $T_0$，参考路长 $L$，竞争分支末尾再加 $u$ 条各自独立成组的单位边。一条候选路用到某个组的两条原候选边时，记为一次配对，记总次数为 $B$。因为原候选组至多两边，它在长度 $T_0$ 的部分用到的不同组数为 $T_0-B$。按[三边组证明中的权重差公式](proof.md#割大小与扰动差值的等价性)，在 $r=1/2$ 时，两倍最小权重差为

$$
(T_0+u)-3L+2(T_0-B)=3(T_0-L)+u-2B.
$$

让 $L\ge T_0+1$ 且能放下所有组的参考边。若要判断是否有路径取得至少 $b$ 次配对，取 $u=3(L-T_0)+2b$，则存在非正权重差当且仅当 $B\ge b$。将 $u$ 减一即可对应严格胜出。在两个构造中参考路均为唯一名义最短。以上联系给出了从旧折扣结果导出三边组下界的直接路线，也保留了固定半径、单位边权和两端串并联结构。本稿的 Max-Cut 归约直接给出最大总度为三、相对于源图线性规模的构造。 [折扣实例的等长性质与简单化](https://www.cs.ox.ac.uk/people/paul.goldberg/papers/CIAC13-gm.pdf#page=6)

**绕行与前沿方法已有背景。** Replacement paths 研究参考最短路上的边失效后如何绕行。前沿搜索已有通用框架。本文在绕行端点固定后处理共享倍率，把组的选择沿拓扑序保留，并证明本稿所定义的最小前沿宽度可由 Cutwidth 保值归约。 [Bernstein，SODA 2010](https://aaronbernstein.cs.rutgers.edu/wp-content/uploads/sites/43/2018/12/SODA_2010_replacements_paths.pdf) · [Kawahara 等，2017](https://doi.org/10.1587/transfun.E100.A.1773)

**精确阈值算法使用经典的参数搜索。** Megiddo 给出了从线性优化算法到比值优化的参数搜索框架。这里绕行段的组代价先被改写为普通非负边权，再在半径区间内用单侧比较处理首次追平和严格失稳。 [Megiddo，1979](https://theory.stanford.edu/~megiddo/pdf/rational.pdf)

**最大遗憾的判定与近似属于给定解的评价问题。** Chassein 与 Goerigk 的定理 7 证明了椭球不确定集下，给定路径的评价问题已是 NP 完全。其支撑函数涉及二范数。这里是分组变量的盒约束，按组差系数的绝对值求和。本文的两边组下界、失稳与正阈值的分离，以及 DAG 的近似上界与近紧下界，都限定于这个共享倍率的模型。 [Chassein 与 Goerigk，定理 7](https://arxiv.org/abs/1606.01180)

**成对边与小集合容忍度有近邻模型。** Yang 等为共享端点的两条相关边规定共同使用时的联合成本，并在这一限制下给出最小成本路径算法。集合容忍度的近期研究为含两个或三个元素的给定集合计算总成本改变的阈值。本文的整个图可以有多个独立组，每个组内边权按同一个倍率变化。 [Yang 等，2016](https://link.springer.com/article/10.1186/s40649-016-0026-y) · [Algorithms for Computing Set Tolerances，2026](https://arxiv.org/abs/2605.10542)

**端点半径可以使用双故障可达性。** Choudhary 给出了双故障的单源可达性索引。本文只需固定源汇及双边删除，因此用两条单位流路和剩余图可达前缀给出线性预处理证明。其应用是把 $r=1$ 的两边组严格判定降为一批故障查询。 [Choudhary，ICALP 2016](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2016.130) · [Pairwise Reachability Oracles and Preservers under Failures，ICALP 2022](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2022.35)

**固定终端的距离压缩已有先例。** Krauthgamer、Nguyen 与 Zondiner 对非负权无向图研究保留给定终端间距离的图小量，证明常树宽图可压到与终端数成正比。本稿对有向拆点图按矩形保留可变边和查询端点。将刚变成常量的边重新加到原宿主袋后，可以继续使用同一树分解的缩减表示。复杂度的改进来自矩形内仅有线性于边长的边会改变权重，以及这种压缩可跨递归复用。 [Krauthgamer、Nguyen 与 Zondiner，2014](https://epubs.siam.org/doi/10.1137/120888843) · [Bodlaender，1996](https://doi.org/10.1137/S0097539793251219)

**平面精确距离查询可加速矩形预处理。** Mozes 与 Prigan 的预印本定理提供近线性预处理和多对数查询时间。这里用边罚项和块内参考步在原平面图上实现块对距离比较，再将该定理用于初始矩形，得到 $(n+m)^{7/3+o(1)}$ 时间。 [Mozes 与 Prigan，2026，定理 1.1](https://arxiv.org/abs/2603.26313)

**两边组判定有细粒度上下界。** 正交向量猜想给出二次时间基线。本稿用共享链把内积编码为绕行差值，经单位权细分后图规模仍线性于向量表大小。归约的单位权目标图树宽二，恰落在二次算法适用的图类中。 [Kane 与 Williams，猜想 1.1](https://arxiv.org/abs/1709.05294)

**一般图上，五团给出匹配的组合下界。** 本稿在两个绕行端点上各选择两个标签，由第五个部件保留一个共享标签。阶段边的机制与 Saha 等人的动态最短路构造有关。二次规模归约蕴含组合五团猜想下的 $5/2$ 指数，也给出不限算法类型的加权五团时间传递。Alman 与 Vassilevska Williams 已给出多项式有界整数权下真正次五次的五团算法，因此稿中仅以组合五团为该指数的假设。 [动态最短路的阶段构造](https://arxiv.org/html/2407.09651v1#S2) · [组合团猜想](https://arxiv.org/abs/1712.08147) · [加权团算法，推论 39](https://arxiv.org/html/2610.06783v1#S5.SS3)

**递归压缩兼容精确次三次全对距离。** Essayag 与 Zabokritskiy 的实权 APSP 预印本定理用在子矩形上，给出 $\widetilde O((n+m)^{2.49824})$ 的一般图界与 $(n+m)^{2.33177+o(1)}$ 的平面图界。这些渐近界调用该定理。组合算法的 $5/2$ 指数有独立证明。 [Essayag 与 Zabokritskiy，定理 1.1](https://arxiv.org/html/2611.17215v3)

**最大遗憾有新的单位权上界。** 线性规模的布尔电路和 3-CNF 编码可用 2026 年的固定宽度次指数 SAT 算法。此前版本中依赖 ETH 的下界已移除。 [固定宽度 SAT 的次指数算法，2026 年 10 月修订版](https://github.com/openai/math/tree/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026)

## 按结果判断原创性

| 结果 | 本轮证据支持的表述 |
| --- | --- |
| 二边组的正面算法 | 当前最有把握的贡献候选。尚未找到同一共享乘性扰动模型下，允许有向环并同时覆盖两种比较阈值的相同算法或定理。 |
| 两边组判定的细粒度复杂度 | 一般有向图的递归距离压缩，以及树宽二、单位权平面 DAG 上二次算法与 OVC 下界的匹配。已有终端压缩定理处理固定权图。 |
| 两边组与三边组的完整分界 | 尚未找到文献同时给出这个模型的二边组算法与三边组 NP 完全性。这条完整分界适合做主定理，三边组下界应明确交代与折扣文献的联系。 |
| 三边组的 Max-Cut 构造 | 已有直接的线性构造，同时给出度三和严格、非严格阈值。已有折扣定理可通过上面的代数对应推出核心困难性。 |
| 参数化算法与拓扑序选择 | 尚未找到同一绕行模型和同一活跃组定义下的完整算法及 Cutwidth 归约。新版归约强制每个相关组的两条候选边可在同一绕行路上共现，因此还覆盖共现剪枝后的宽度。 |
| 固定路对的端点公式和一般方法 | 逐组端点最小化来自盒约束上的线性目标。绕行、前沿动态规划和 Cutwidth 均有已有基础。 |

检索覆盖了 shortest-path stability radius、necessary optimality、grouped or correlated perturbations、shortest paths with bundles、replacement paths、frontier-based search 和 Cutwidth 等表述，并针对分组规模、固定参考路径、严格与非严格阈值交叉检索。上述判断限定于本轮核实的文献及此处精确定义的模型。

## 稿件定位

当前主文以失稳判定的复杂性分界和细粒度上下界为主线，并给出最大遗憾的分离结果。DAG 的起终点依赖数影响稳定性判定的时间，能够共现的混合组数决定最大遗憾算法的状态。即使前两个数都为零，最大遗憾的正阈值仍是 NP 完全问题。内部半径下 DAG 的近似指数关于共现组数近紧，端点半径有常数近似。精确半径、详细树分解压缩和前沿算法放在附录。

CCF 的计算机科学理论目录将 ESA、ISAAC、STACS 列入 B 类。ESA 2026 的 Track A 征稿明确覆盖算法的理论分析。该届要求正文含摘要不超过 500 行，参考文献及明确标记的附录可排除。当前稿件以这一方向为目标，具体格式与时间以拟投届次的正式征稿为准。 [CCF 理论目录](https://www.ccf.org.cn/Academic_Evaluation/TCS/) · [ESA 2026 官方征稿](https://algo-conference.org/2026/esa/)

LIPIcs 要求披露实质性的生成式 AI 使用，并由署名作者核验内容和承担责任。研究稿记录了 Codex 在算法、证明、复核与撰写中的实际用途。本轮尚无署名作者独立复核记录。 [Dagstuhl 的生成式 AI 政策](https://drops.dagstuhl.de/docs/gen-ai) · [LIPIcs 作者说明](https://www.dagstuhl.de/publishing/series/details/LIPIcs)
