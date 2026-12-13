# 随机只读一次 DNF 的并行查询成本

[GitHub 中文首页](output/github/batched-read-once-dnf/README.md) · [English overview](output/github/batched-read-once-dnf/README.en.md) · [完整展示包](output/batched-read-once-dnf-github.zip)

本地研究工作区保留初始推导、每轮复核和原始运行记录。**对外展示目录为 [output/github/batched-read-once-dnf](output/github/batched-read-once-dnf/)**。其中有可直接阅读的数学证明、命令行示例、精确求解器、检查数据和 Lean 源码。

## 三条阅读路径

- [为达到目标成本比需要多少轮](output/github/batched-read-once-dnf/docs/rounds.md)和[少轮时的成本上下界](output/github/batched-read-once-dnf/docs/cost.md)给出适用范围、构造与反例。
- [两轮扫描与任意轮分拆算法](output/github/batched-read-once-dnf/docs/algorithms.md)和[接近逐位查询的算法](output/github/batched-read-once-dnf/docs/deadline.md)可在给定项宽上计算最优期望成本。
- [核验范围](output/github/batched-read-once-dnf/docs/verification.md)和[文献对照](output/github/batched-read-once-dnf/docs/references.md)区分数学推导、形式化引理、有限计算与已知结果。主定理尚未经过独立同行复核。

~~~sh
cd output/github/batched-read-once-dnf
python3 demo.py 1 3 4 --table --rounds 8
python3 verify.py
python3 verify.py --lean
~~~

## 本地档案

原始[项目说明](README.initial.md)、[派发任务](NEXT_TASK.md)、[固定轮数推导](PROOF_DRAFT.md)和[初始文献清单](LITERATURE.md)保留供追溯。修订工作见[双向界复核](reviews/round_cost_v2.md)、[文献复核](reviews/literature_v2.md)、[接近逐位查询复核](reviews/near_serial.md)及[展示包验收](reviews/github.md)。后者说明如何从展示目录重建 ZIP。
