# GitHub 展示包验收

2026 年 12 月 13 日，上海时间。主入口为 [中文版](../output/github/batched-read-once-dnf/README.md)和[英文概览](../output/github/batched-read-once-dnf/README.en.md)。[交付 ZIP](../output/batched-read-once-dnf-github.zip)只包含展示目录中的白名单文件。工作区保留[初始说明](../README.initial.md)、原始推导、历轮记录、局部反例及个人环境记录。没有创建远程仓库、推送内容或替项目指定许可证。

## 版本对应

- [基本模型](../output/github/batched-read-once-dnf/docs/model.md)承接[初始推导](../PROOF_DRAFT.md)的证书和末轮要求，补充公平逐位策略的归纳证明。
- [目标成本](../output/github/batched-read-once-dnf/docs/rounds.md)和[少轮成本](../output/github/batched-read-once-dnf/docs/cost.md)分别展开[双向界复核](round_cost_v2.md)的定理 1 和 2。前者保留随机选定的首次触及时机，后者保留概率比的例外事件及两个反例。
- [精确求解](../output/github/batched-read-once-dnf/docs/algorithms.md)来自[前缀结构](two_round_exact.md)、[分拆算法](residual_partition_dp.md)，[模型扩展](../output/github/batched-read-once-dnf/docs/extensions.md)结合了[等宽族复核](tribes_batches.md)和双向界的非公平推论。
- [接近逐位查询](near_serial.md)补充缩放超额、最坏超额主项与缺额参数化程序。它来自原始分拆表的观察，并附一般数学论证，独立查重仍有限。
- [展示版核验说明](../output/github/batched-read-once-dnf/docs/verification.md)与[文献复核](literature_v2.md)分开记录计算、形式化和相关工作的边界。

## 验收方法

从项目根目录运行 [打包器](../checks/package_github.py)，以下命令假定 Lean 4.36.0 在可执行路径中。运行环境为 macOS 27.2.1，Darwin arm64，Python 3.14.6，TeX Live 2026。查看[本次原始输出与 SHA-256](../checks/github_verification.txt)。

~~~sh
python3 -B checks/package_github.py --lean lean --check-tex
shasum -a 256 output/batched-read-once-dnf-github.zip
~~~

白名单 34 个文件，核对 111 个相对链接、表格列数、公式分隔符、SVG 结构和 Lean 源码一致性。提取 735 个数学表达式用 pdfLaTeX 草稿模式查语法。首次检查发现条件期望中的中文文本不适合该语法检查，改为明确定义的外部赋值变量后通过。首页图已在本地渲染目检。未对线上 GitHub 的实际渲染及全部外链逐项进行可用性测试。

压缩包在独立临时目录解压并逐文件与白名单源比较，再运行命令行示例和全部 Python、Lean 核验。通过后才替换本地 ZIP。公开目录本身不依赖 TeX。本次记录可复核全部 18 条公理输出。一般数学结论尚未经过独立同行审查。
