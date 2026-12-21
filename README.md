# 文献导航 · Local Research Library

一个离线文献检索工具。每篇论文一张卡片，打开 PDF 前就能看到**主要结论和关键图**。

[下载示例 ZIP](https://github.com/pengzilong1234-dot/local-research-library/archive/refs/heads/main.zip)，解压后双击 `index.html` 即可试用。无需安装，示例论文和数据均为虚构。

![文献库总览，左侧按研究主题分类，上方可搜索和筛选，下方四张论文卡片展示结论和关键图。](.github/library-overview.png)

可以按作者、期刊、关键词或图号搜索。试着搜 `4.17 μs`，找到右上角那篇论文。点 **详情**，就能看到研究方法、关键图和相关的组会汇报。

<p align="center">
  <a href=".github/paper-details.png"><img src=".github/paper-details.png" width="620" alt="单篇论文详情，包含研究问题、主要发现、关键图、方法与限制、关联汇报和原文位置。"></a>
</p>

## 用自己的文献

建库时无需移动原文件。整理后，打开 `paper-nav.html` 就能查论文、看笔记，还能从关键图跳到 PDF 对应页。

如果用 AI 助手建库，把项目、论文和笔记的本地路径告诉它，再发这段话。

> 请按 `skills/local-paper-nav/SKILL.md` 整理这篇论文和我的笔记。用中文概括主要结论，选出 1–3 张支持结论的图，标明原文页码。保留原文件位置，先生成预览供我核对。

想自己整理，可以看[建库教程](skills/local-paper-nav/references/workflow.md)。处理 PDF 需要 Python 3.10+ 和 Poppler。

<details>
<summary>English</summary>

Search your papers offline and see the main findings and figures before opening a PDF. Unzip the [demo](https://github.com/pengzilong1234-dot/local-research-library/archive/refs/heads/main.zip), open `index.html`, and search for `4.17 μs`. The demo uses fictional papers. [Build your own library](skills/local-paper-nav/references/workflow.md#english-workflow).

</details>

[AI 助手使用说明](skills/local-paper-nav/SKILL.md) · [反馈问题](https://github.com/pengzilong1234-dot/local-research-library/issues) · [MIT License](LICENSE)
