# ESA Track A 投稿稿源文件

稿件采用 ESA 2026 官方征稿指定的 SoCG LIPIcs v0.9 和 LIPIcs v3.1.3。拟投稿届次的官方征稿发布后，请复核版式、篇幅和截止时间。

把源文件 ZIP 上传到 Overleaf 作为新项目，将主文件设为 paper.tex，编译器设为 pdfLaTeX。本地可在解压目录运行以下命令。

    latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex

在 paper.tex 首页设置处替换作者、单位和国家，补充通讯邮箱，并同步修改页眉和版权署名。提交前应由署名作者审阅数学证明、引用及生成式 AI 使用说明，再检查首页的 Lines 计数及表格、公式等实际内容行数。

- [ESA 2026 官方征稿](https://algo-conference.org/2026/esa/)
- [LIPIcs 作者说明](https://www.dagstuhl.de/publishing/series/details/LIPIcs)
- [Dagstuhl 生成式 AI 政策](https://drops.dagstuhl.de/docs/gen-ai)
