# 文献导航 · Local Research Library

**只记得图号、一句话，或图里的某个数字？** 在本地搜到论文，先看研究条件、主要结论和关键图，再打开原文、笔记或当时做的分析。

[下载样板 ZIP](https://github.com/pengzilong1234-dot/local-research-library/archive/refs/heads/main.zip)　·　[看图上手](#看图上手)　·　[更多用法](#更多用法)　·　[用自己的文献](#用自己的文献)　·　[Skill](skills/local-paper-nav/SKILL.md)　·　[English](#english)

![两张论文卡片。左侧比较三组探针间距下的相位差，右侧展示同频信号的峰值时延。](.github/search.png)

解压后双击 **`index.html`**，可以直接离线体验，无需启动服务。样板包含 8 篇虚构论文、18 张示意图和 3 份配套资料。作者和数据均为虚构，期刊名称用于演示检索。

## 看图上手

### 1. 从图号找回论文

在搜索框输入 **`Lin 图 2a`**。右侧显示“1 条结果 · 2 个文件”，因为同一篇论文的两个副本共用一张卡片。点“详情”可以分别查看文件位置。

![按作者和图号检索。结果卡片列出图 2a、图 2b 和图 3，并标出先看哪一张。](.github/find-a-figure.png)

### 2. 对照相邻两张图

点开 **图 2a**，看 10 mm 这一组。为什么原值是 4.00 rad，记录的相位却变成了负数？按 **→** 切到 **图 2b**。虚线继续上升，橙线在约 7.85 mm 处从 π 附近跳到 −π。仅凭这个负值，还不能断定波改变了传播方向。

![图 2b 的大图窗口。图下方说明如何读两条曲线，以及连续扫描示例能解释什么。](.github/figure-reader.png)

### 3. 回到当时的分析

点图窗右下角的 **查看分析**。表格里前两组的相位差和相位主值相同，第三组的 4.00 rad 减去 2π 后约为 −2.28 rad。点表格下方的论文标题，就能回到这篇论文的摘要。

![关联分析列出了三组间距的相位差和相位主值，第三组的负值以橙色标出。](.github/linked-analysis.png)

<details>
<summary><strong>打开这篇论文的阅读笔记</strong></summary>

回到首页，点顶部的 **打开笔记**。这份笔记保留了波数换算公式，也记下了下次讨论要核对的相干性问题。

![双探针测量笔记中保留着换算公式、待讨论的问题和关联论文链接。](.github/reading-note.png)

</details>

## 更多用法

搜索覆盖已整理的题录、导读、图号、检索词和文件路径。可以先试这几种记法。

| 还记得什么 | 输入 | 能找到什么 |
| --- | --- | --- |
| 当时讨论的问题 | `第三组怎么变负了` | 与这句检索词关联的探针间距示例 |
| 第一作者和期刊 | `作者:Lin 期刊:PSST` | 同时满足两个条件的论文 |
| 图里的一个数字 | `4.17 μs` | 电流与发光峰值相差八分之一个周期的例子 |
| 组会主题 | `呼吸振荡` | 论文、汇报提纲和同主题资料 |

<details>
<summary><strong>从一个数字找到论文，再打开组会提纲</strong></summary>

搜 **`4.17 μs`**，点 **查看摘要**。图 3a 比较峰值时刻，图 3b 比较频谱主峰。两路信号的主频相同，峰值时刻仍然可以不同。

![摘要把研究问题、主要发现、图 3a 和图 3b、比较条件、局限以及关联汇报放在同一处。](.github/paper-guide.png)

在“关联阅读与分析”中打开 **呼吸振荡组会汇报**。提纲下方也有返回论文的链接。

![组会提纲包含周期划分、发光区域、信号同步和采样频率四个讨论点。](.github/talk-outline.png)

</details>

<details>
<summary><strong>收藏要对照的论文，下次从关键图接着读</strong></summary>

搜 **`波间耦合`**，点两张卡片右上角的星标，再从左侧打开 **我的收藏**。在其中一篇的详情里选择 **设为正在阅读**，下次打开导航就能从顶部直达它的首张关键图。

![收藏视图并排显示两篇论文。顶部保留正在阅读的论文和“先看图 5”入口。](.github/reading-list.png)

</details>

## 用自己的文献

个人版能从关键图跳回 PDF 中的不同位置。下图用一份两页的合成文档生成。点 **PDF 第 2 页** 看原图，点 **正文第 1 页** 核对 45° 的相位滞后是怎么设定的。公开样板用虚构摘要演示这一步，不附带论文。

![个人版读图窗口。两条曲线的峰值相差 4.17 μs，底部有原图页和正文依据页两个独立入口。](.github/pdf-evidence.png)

先选一篇允许处理的 PDF 和一份笔记。文件可以留在资料库内现有的目录里。个人库和公开项目建议分开放置。

### 让编程助手协助

把项目和指定资料目录交给能读取本地文件的助手。可直接让它阅读 [SKILL.md](skills/local-paper-nav/SKILL.md)。如果助手支持安装本地技能，也可以把整个 `skills/local-paper-nav/` 文件夹复制到其技能目录。单独安装后，仍要提供同一版本的公开 `index.html` 作为模板。

```text
请按 skills/local-paper-nav/SKILL.md 整理我指定的论文和笔记。
保留原目录。每篇用中文说明研究问题、比较条件和主要发现。
选一至三张真正支持结果的图，保留坐标和图例，链接到原 PDF 的实际页码。
先生成待复核稿。逐篇回看原图和正文，核对数字与解释后再生成个人版。
只处理指定文件，列出未能核实的内容。不要发布任何资料或索引。
```

### 自己制作

在仓库根目录运行下面的命令。生成器使用 **Python 3.10+** 的标准库，PDF 处理需要 Poppler 的 `pdftotext` 和 `pdftoppm`。假设相邻资料目录里已有 `papers/study.pdf`。

```sh
python skills/local-paper-nav/scripts/cards.py draft --root "../MyLibrary" --file "papers/study.pdf"
```

按 [字段和复核说明](skills/local-paper-nav/references/workflow.md) 填写生成的 JSON。随后用 `proof` 生成待复核稿，逐图检查并记录复核结论。用 `check` 和 `build` 生成个人版。脚本会检查文件指纹、图注位置、正文依据和复核记录，选图及科学判断仍需阅读原文。没有可靠文字层的扫描件需要单独处理。

| 文件或目录 | 用途 |
| --- | --- |
| `paper-nav.proof.html` | 核对图件和文字，保留此前通过检查的版本 |
| `paper-nav.html` | 个人文献导航。点图可跳到原图页及正文依据页 |
| `paper-nav.cards/` | 每份资料的可编辑记录、原文定位与复核意见 |
| `paper-nav.assets/` | 从自己的 PDF 提取的缩略图和大图 |

<details>
<summary><strong>已有旧版导航，如何保留资料和收藏？</strong></summary>

先在旧网页侧栏导出收藏与最近记录，备份旧 HTML。不要用演示页覆盖自己的资料。迁移已有题录时，保留原 ID、路径、检索别名和关联，在副本中逐篇添加导读。新模板也能显示没有 guide 的旧条目。生成器的输入是单独的 JSON 记录，不会自动迁移旧 HTML。

浏览器阅读记录与页面路径有关。更换电脑或路径时，在新页面导入记录，只有 ID 匹配的项目能够恢复。搬迁个人库时，保留原文、笔记、页面和两个生成目录的相对位置。部分 PDF 阅读器会忽略跳页参数，可按页面显示的 PDF 页序定位。

</details>

<details>
<summary><strong>公开仓库和个人资料怎么分开？</strong></summary>

网页不扫描硬盘，生成工具也不向外上传文件。个人导读、裁图、笔记和阅读记录可能包含不宜公开的信息，请留在自己的设备上。使用外部助手前，请确认有权将资料交给它。反馈问题时可用虚构条目复现。

</details>

## English

**Local Research Library** is an offline, illustrated index for papers, notes, analyses and slides. Unzip the project and open `index.html`. Search for `Lin Fig. 2a`, open the first chart, then use the arrow keys to compare figures. The demo uses eight fictional papers, 18 plots and three supporting documents. No server is needed.

[Search by figure](.github/find-a-figure.png) · [Read the chart](.github/figure-reader.png) · [Check the analysis](.github/linked-analysis.png) · [Jump to PDF pages in a personal library](.github/pdf-evidence.png)

For your own library, use the bundled [assistant skill](skills/local-paper-nav/SKILL.md) or the [manual workflow](skills/local-paper-nav/references/workflow.md#english-workflow). The generator uses Python 3.10+ and Poppler. It verifies source files, caption locations and recorded reviews. You choose the evidence and check its interpretation. Keep your own PDFs, extracted figures and generated index out of the public repository.

## Tests

Run from the repository root. The web tests use Node.js 18+ without third-party packages. The Python tests create a temporary two-page document and require Poppler.

```sh
node tests/demo.cjs
python tests/test_cards.py
```

[MIT License](LICENSE) · [问题与建议 / Issues](https://github.com/pengzilong1234-dot/local-research-library/issues)
