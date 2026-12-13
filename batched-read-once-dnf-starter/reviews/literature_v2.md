# 文献复核补充

2026 年 12 月 13 日，上海时间。承接[初筛](../LITERATURE.md)和[第一轮逐篇核查](literature.md)，用于[双向界](round_cost_v2.md)。[公开文献表](../output/github/batched-read-once-dnf/docs/references.md)逐条记录版本、页码、定理、输入分布、反馈与适用范围。

## 核对和判断

Hellerstein 等 v1 PDF 第 2 节 p. 4 和第 2.1 节 Theorems 1–2 p. 5 说明逐位最优的次序和固定排列的最坏差距，HTML 版的定理序号不同。Boros 与 Ünlüyurt 的原章节仅查到书目信息及上述转述，公平版本在[基础事实](../output/github/batched-read-once-dnf/docs/model.md)另给归纳。Agnetis 等式 (1) 确实给出了公平单项 AND 的费用。Chrobak 等 Theorem 1(b) 的证明 p. 462 已有随机几何平移。以上三部分按已有结果或技术先例处理。

Agarwal 等 Remark 1.1，Ghuge 等附录 A，Deshpande 等 Theorem 4.2 和 Tan 等 Theorem 1.1 分别说明整批允许失败、非单位费用、指数目标值和批启动费对归约的限制。公平三位 AND 是启动费对偶无法恢复轮数限制的具体反例，计算见公开文献表。

查重结论限于已核实的来源。尚未在这些材料中找到直接给出本模型的目标成本比所需轮数、统一少轮界或接近逐位时的精确超额的结果。最后一项是在题名检索后推导的，现有题名查询未对它单独覆盖。不能推断不存在其他重合结果。

## 查阅记录

环境为 macOS 27.2.1，arm64，Python 3.14.6。按题名检查的四个查询各取十五条，保留未去重的 [60 条 Crossref 元数据](../checks/crossref_titles_v2.tsv)。题名匹配只用于找候选文献。七篇原文使用 pdftotext 保留版面转换后定位，核对位置见公开文献表。原文版权材料未打入展示包。复核时可在项目根列出检索式，再对已取得的相同版本使用下述命令。

~~~sh
cut -f 1 checks/crossref_titles_v2.tsv | uniq -c
pdftotext -layout hklw.pdf hklw.txt
sed -n '188,265p' hklw.txt
rg -n 'Theorem 1\.1|Theorem 4\.2|Remark 1\.1|Theorem A\.1|Theorem 1\(b\)' aak.txt dhk.txt ggn.txt txn.txt bid.txt
rg -n 'Equation \(1\)|\(1\)' ahlr.txt
~~~
