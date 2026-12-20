# 文献导航 · Local Paper Nav

**还没打开 PDF，就能看到论文做了什么、结论在哪些条件下成立，以及最值得先看哪张图。** 点图查看读图提示，再回到原文、阅读笔记或当时做的分析。

[下载样板 ZIP](https://github.com/pengzilong1234-dot/local-paper-nav/archive/refs/heads/main.zip)　·　[用自己的文献](#用自己的文献)　·　[Skill](skills/local-paper-nav/SKILL.md)　·　[English](#english)

![图文卡片示意。左侧比较三组探针间距下的相位差，右侧展示同频但不同相的两路信号。](.github/search.png)

## 为什么第三组变成了负数？

解压后双击 **`index.html`**。样板只有一个网页，断网可用，无需启动服务。

1. 搜 `Lin 图 2a`，在第一张卡片里看三组探针间距的对照。
2. 点 **图 2a**，再按右方向键切到图 2b。随着间距增大，相位差越过 π 后折回到负值。
3. 点 **查看分析**，对照表格里 10 mm 那一行。4.00 rad 减去一周后约为 −2.28 rad。回到论文，还可以打开当时的相位差笔记。

| 还记得什么 | 可以搜 | 能看到什么 |
| --- | --- | --- |
| 只记得一句话 | `第三组怎么变负了` | 用记忆词找到探针间距的例子 |
| 作者和期刊 | `Lin PSST` | 一篇论文的两个文件，合在同一张卡片里 |
| 只记得图中的数字 | `4.17 μs` | 两路信号同频，峰值却不在同一时刻 |
| 想找文献和汇报 | `呼吸振荡` | 论文、关联汇报和同主题资料 |

样板包含 **8 篇虚构论文、18 张原创示意图和 3 份配套资料**。作者、研究结论与数值仅供演示，期刊名称用于测试检索。示例通过内嵌数据预览，没有真实论文附件。搜索范围是已整理的题录、导读、图号、检索词和路径。

## 用自己的文献

先选一篇允许处理的 PDF 和一份笔记。原文件可以留在资料库内现有的目录里。个人库和公开项目建议分开放置。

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

**Local Paper Nav** is an offline, illustrated index for papers, notes, analyses and slides. Open `index.html`, search for `Lin Fig. 2a`, select the first chart and use the arrow keys to compare figures. All eight papers and 18 plots are fictional examples. No web server is needed.

For your own library, use the bundled [assistant skill](skills/local-paper-nav/SKILL.md) or the [manual workflow](skills/local-paper-nav/references/workflow.md#english-workflow). The generator uses Python 3.10+ and Poppler. It verifies source files, caption locations and recorded reviews. You choose the evidence and check its interpretation. Keep your own PDFs, extracted figures and generated index out of the public repository.

## Tests

Run from the repository root. The web tests use Node.js 18+ without third-party packages. The Python tests create a temporary two-page document and require Poppler.

```sh
node tests/demo.cjs
python tests/test_cards.py
```

[MIT License](LICENSE) · [问题与建议 / Issues](https://github.com/pengzilong1234-dot/local-paper-nav/issues)
