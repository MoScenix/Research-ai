# 想把成本压到给定倍数，需要多少轮

[首页](../README.md) · [模型与记号](model.md) · [少轮成本](cost.md) · [非公平情形](extensions.md)

在[基本模型](model.md)下令 $\Delta=\log^*n-\log^* B$。对 $2\le B\le n$ 有一致的双边界

$$
\mathcal R_B(n)=\Theta\left(\frac{\log n}{\log B}(1+\Delta)\right).
$$

若 $B$ 和 $\Delta$ 同时趋于无穷，主项为 $(1+o(1))\Delta\log n/\log B$。另外，对每个固定 $\epsilon>0$，

$$
\mathcal R_{1+\epsilon}(n)=\Theta_\epsilon(\log n\log^*n).
$$

最难的部分是下界。搜索真项的过程和排除长项的过程可以在同一轮重叠。要证明两个轮数因子相乘，必须限制这种重叠能节省多少轮。

## 1. 单个 AND 能查多深

记 $A_h(w)$ 为 $h\ge1$ 轮、$w$ 位公平 AND 的最优成本。只需沿全一分支安排各批，遇到零就停止。故在整数深度上

$$
A_h(w)=\min_{0=s_0\le\cdots\le s_h=w}
\sum_{\ell=1}^h(s_\ell-s_{\ell-1})2^{-s_{\ell-1}}.
$$

这个期限模型的来源见[文献对照](references.md)。截短深度可知 $A_h$ 随宽度非减。若 $1\le s\le w$，把额外的位追加到最后一批，得到

$$
A_h(w)\le A_h(s)+w-s\le2^{w-s} A_h(s),
$$

其中 $A_h(s)\ge1$ 且 $1+w-s\le2^{w-s}$。

**深度与费用。** 若 $A_h(w)\le T$，$T\ge2$，则 $\log^*w\le h+\log^*T+O(1)$。事实上每步满足 $s_{\ell+1}\le s_\ell+T2^{s_\ell}$。令 $u_\ell=s_\ell+2T$，由 $1+3T\le2^{2T}$ 有 $u_{\ell+1}\le2^{u_\ell}$，从 $2T$ 开始迭代即可。

反过来，取偶数 $D\ge8$，第一批深度为 $D_0=D$，以后 $D_{\ell+1}=2^{D_\ell/2}$，实际深度截到 $w$。额外成本至多 $\sum_{\ell\ge0}2^{-D_\ell/2}\le1/8$，因为未截断序列每次增加至少 2。又 $D_{\ell+1}/4\ge2^{D_\ell/4}$，比较[迭代对数对应的指数塔](model.md)，可知 $w\ge D$ 时至多用 $\log^*w-\log^*D+O(1)$ 轮。短项一批即完。后文统一用成本上界 $D+1$。

## 2. 停止记录能透露多少信息

沿用 [三种分布与似然比](model.md)。设 $0<u<v$。在累计费用将达到 $v$ 的那批**付款前**停止。从累计费用将达到 $u$ 的那一批起，至多收取 $h$ 批答案，随后免费记录下一批计划大小。两种停止条件先到者生效，若已终止，计划大小为零。记该记录为 $H$。用自然对数定义相对熵，则

$$
D_{\rm KL}(Q_H\Vert(P_j)_H)
\le 2^{1-j}u+\frac{4\,2^{-j}v}{A_h(j)}.
\tag{1}
$$

当 $h=0$ 时只保留第一项。

**证明。** 对记录似然比的乘积取对数，在 $Q$ 下逐项求期望。对某一宽 $w\ge j$ 的项，先按 $Q$ 固定所有其他项的完整赋值。令本项始终回答一，设在此分支停止前共观察它的 $s$ 位。即使这条分支离开 $Q$ 的支撑，逐输入正确性仍保证策略有定义。首次收到本项答案的批次、它是否在跨过 $u$ 之前，均由其他项和策略确定。

若 $s=0$ 贡献为零。否则本项始终没有出现零，恰好等价于这 $s$ 个指定位置全一。一旦见零，后续再怎么查，该项似然比都恒为 $1/(1-q)$，其中 $q=2^{-w}$。所以该项对数因子的条件期望恰为固定 $s$ 位投影的相对熵。即使 $s=w$ 也成立，此处约定 $0\ln0=0$。由 $\ln x\le x-1$，它至多为

$$
\chi^2_{w,s}=\frac{q^2(2^s-1)}{(1-q)^2}\le2q\,2^{s-w}.
$$

最后使用 $(2^s-1)/(2^w-1)\le2^{s-w}$ 和 $(1-q)^{-1}\le2$。

在跨过 $u$ 的批次以前首次读到的项称为早期项。逐路径至多有 $u$ 个，前面的首次触及判定不受本项值影响。对其他项解除条件再求和，早期项合计贡献至多 $2^{1-j}u$。

余下收到答案的项在其全一分支的正增量深度为 $0=s_0<s_1<\cdots<s_b=s$，$b\le h$。在 $Q$ 下达到第 $\ell$ 次增量的条件概率至少为

$$
\frac{2^{-s_{\ell-1}}-q}{1-q}\ge \frac12 2^{-s_{\ell-1}},
$$

因为 $s_{\ell-1}<w$。见零后再查只会增加实际费用。因此该项条件平均费用至少为 $A_h(s)/2$。由第 1 节的延长不等式，信息贡献至多为该费用乘 $4q/A_h(w)$。解除条件并对项求和，利用 $w\ge j$ 和停止前总费用小于 $v$ 即得式 (1)。零批答案时没有晚期项。

[精确有理数核验](../checks/check_stopped_transcripts.py)逐一比较了停止事件、记录概率、对数分解及上界。

## 3. 一系列具有谐和尾的公式

对每层 $1\le j\le d$，取使 $(1-2^{-j})^{m_j}\le1/2$ 的最小正整数 $m_j$，放入这么多个宽 $j$ 的不相交项。于是 $m_j=\Theta(2^j)$，该层全假概率在 $(1-2^{-j})/2$ 与 $1/2$ 之间。首因子 $1-2^{-1}=1/2$，其余因子的乘积至少为 $1-\sum_{j\ge2}2^{-j}=1/2$，故

$$
p_{<j}\asymp2^{-j}\quad(1\le j\le d+1),
\qquad m=\Theta(2^d),\qquad n_d=\Theta(d2^d).
$$

将前 $s$ 项夹在相邻两层的末尾之间，可知都失败的概率为 $\Theta(1/(s+1))$。所以 $V=O(d)$。选满足 $n_d\le n$ 的最大 $d$。相邻规模的比值有界，故 $d=\log n-O(\log\log n)$。由[补齐论证](model.md)，若在规模 $n$ 上 $r$ 轮保证倍数 $B$，则本族上存在 $r$ 轮策略，$\mathbb E_P S_r\le CBd$，其中 $S_t$ 是前 $t$ 批累计费用，$C$ 为绝对常数。

## 4. 统计同一次全假执行经过的区间

令 $\tau(x)$ 是 $S_t$ 首次达到 $x$ 的批次，未达到记为无穷。在 $Q$ 下每项都必须见零，故 $S_r\ge m$。取 $M\ge2$，定义

$$
u_j=2^j/M,\qquad v_j=MB2^j,\qquad
\mathcal J=\{j:\lceil\sqrt d\rceil\le j\le d,\ v_j\le m\}.
$$

令 $F_j$ 表示 $\tau(v_j)$ 有限且 $\tau(v_j)-\tau(u_j)\le h$。第 2 节的记录可判定此事，两门槛在同批跨过也计入。恰好相差 $h$ 轮时需要免费记录下一批的大小。

若 $A_h(\lceil\sqrt d\rceil)\ge M^2B$ 或 $h=0$，式 (1) 至多为 $6/M$。Pinsker 不等式给出

$$
Q(F_j)\le P_j(S_r\ge v_j)+\sqrt{3/M}.
$$

因 $P(S_r\ge v_j)\ge p_{<j}P_j(S_r\ge v_j)$ 且 $\sum_{j:v_j\le x}v_j\le2x$，有

$$
\sum_{j\in\mathcal J} P_j(S_r\ge v_j)
\le\frac{O(1)}{MB}\sum_{j\in\mathcal J} v_j P(S_r\ge v_j)
\le O(d/M).
$$

现在回到**同一条** $Q$ 路径。每个 $t$ 对差值 $\tau(v_j)-\tau(u_j)$ 有贡献，当且仅当 $u_j\le S_t<v_j$。这样的整数 $j$ 至多有 $\lceil\log(M^2B)\rceil$ 个。若 $F_j$ 不成立，差值至少为 $h+1$。取期望得到

$$
r\lceil\log(M^2B)\rceil
\ge(h+1)\left[|\mathcal J|(1-\sqrt{3/M})-O(d/M)\right].
\tag{2}
$$

先取足够大的固定 $M$。若 $\log B\le d/2$，则大 $d$ 时 $|\mathcal J|\ge d/3$。第 1 节允许选 $h=\max(0,\Delta-C_1)$，其中 $C_1$ 为足够大的绝对整数。理由是 $\log^*\lceil\sqrt d\rceil\ge\log^*n-O(1)$，而 $\log^*(M^2B)\le\log^*B+O(1)$。这就给出统一下界。若 $\log B>d/2$，则 $\Delta$ 和 $\log n/\log B$ 均有界，至少需要一轮已足够。

当 $B,\Delta$ 同时发散，取 $M=\log B$。仍可取 $h=\Delta-O(1)$。此时 $\log B=o(d)$，否则某子序列上 $B$ 至少为 $n$ 的固定正次幂，与 $\Delta$ 发散矛盾。于是 $|\mathcal J|=(1-o(1))d$ 且重叠数为 $(1+o(1))\log B$，式 (2) 给出系数为 1 的下界。

## 5. 达到上界的策略

按宽度顺序把项切成连续块。先解决整个当前块再进入下一块。块内各项并行推进，见零就放弃该项，任一项成功就停止。进入某块只依赖先前块，故可按未条件化的单项平均成本为整个到达的块计费。记 $I$ 为首真排名，全假时取 $m$，$J$ 是包含 $I$ 的块的末尾排名。

**大倍数。** 取 $D=2\lceil\log B\rceil$，$g=\lfloor B/(D+1)\rfloor\ge2$。依次取块终点 $g,g^2,\ldots$，截到 $m$。因 $J\le gI$，按第 1 节的深度安排，期望成本至多 $(D+1)gR\le BV$。每块至多 $\Delta+O(1)$ 轮，总块数至多 $\lceil\log n/\log g\rceil$。当 $B,\Delta$ 同时发散，$\log g\sim\log B$ 和 $\log n/\log B\to\infty$ 给出匹配主项。

**接近逐位基准。** 对 $0<\epsilon\le1$，取 $\delta=\epsilon/8$。从上个终点 $s$ 开始，下一块终点为 $\min(m,\lfloor(1+\delta)(s+1)\rfloor)$。于是块数为 $O_\epsilon(\log(n+1))$，$J\le(1+\delta)I$。块中每项的前 $\lceil\log(9/\delta)\rceil$ 位逐位查，余下的位采用初始深度 8 的方案，每项额外成本至多 $\delta$。每块最多 $\log^*n+O_\epsilon(1)$ 轮。由块入口的独立性，

$$
\mathbb E\sum_{i\le J}(c_i+\delta)
\le V+2\mathbb E(J-I)+\delta\mathbb E J
\le V+(3\delta+\delta^2)R\le(1+\epsilon)V.
$$

这也覆盖有界的 $B\ge2$。对于 $1<B<2$ 的固定目标，下界由 $B=2$ 与单调性得到。

## 6. 对数轮数的推论

任取固定 $c>0$，有

$$
\log G_{\lfloor c\log n\rfloor}(n)=(1/c+o(1))\log^*n.
$$

固定 $0<\gamma<1$，代入 $B_\pm=2^{(1\pm\gamma)\log^*n/c}$。此时 $\log^*B_\pm=o(\log^*n)$，由主项系数为 1 的结论，对应的必要轮数分别落在 $\lfloor c\log n\rfloor$ 两侧。令 $\gamma$ 趋于零即得。它刻画的是对数成本的主项，不能直接解出每个轮数上的常数倍成本。
