# 从 PDF 到个人图文库

[返回样板说明](../../../README.md) · [技能入口](../SKILL.md) · [English workflow](#english-workflow)

示例网页开箱即用。以下流程用于整理自己的资料。转换工具需要 Python 3.10 或更高版本，使用标准库。处理 PDF 还需要能从命令行运行的 `pdftotext` 和 `pdftoppm`（Poppler）。脚本不调用网络或模型服务，文字解读可由你自己或获得授权的助手填写。

## 1　准备工作目录

打开仓库根目录，在仓库外建一个资料目录。以下例子使用 `../MyLibrary`。如果你已经有文献库，可以直接指定它，原文件不必移动。所有 `--file` 参数相对资料目录书写，目录间用 `/`。

```text
local-research-library/
  index.html
  skills/local-paper-nav/scripts/cards.py
MyLibrary/
  papers/study.pdf
  notes/meeting.md
```

```sh
python --version
pdftotext -v
pdftoppm -v
python skills/local-paper-nav/scripts/cards.py draft --root "../MyLibrary" --file "papers/study.pdf"
python skills/local-paper-nav/scripts/cards.py draft --root "../MyLibrary" --file "notes/meeting.md"
```

如果系统的 Python 命令是 `python3` 或 `py -3`，替换以上及下文的 `python`。工具只处理指定的 PDF、Markdown、HTML 和 PPTX。每次 draft 会在资料目录的 `paper-nav.cards/` 新建一份 UTF-8 JSON，并打印文件位置。再次添加同一内容会停止，原记录保留。

如果使用独立安装的技能，调用实际安装目录下的 `scripts/cards.py`。生成待复核稿和成稿时另加 `--template "下载的项目目录/index.html"`。模板使用同一版本的原始公开样板。

## 2　填写记录

每篇一份 JSON。经核对的文件名、题名、作者和图件信息才能进入导读。无需修改公开样板。

| 字段 | 填写方法 |
| --- | --- |
| `id`、`schema`、`sha256`、`type`、`pages` | 草稿自动生成。页数含封面。内容改变时另起新记录 |
| `path`、`copies` | 原文件及内容完全相同的其他相对路径。移动文件后改路径并重新检查链接。同题不同版本分开处理 |
| `title`、`label` | 原题、便于回忆的短标题。草稿中的 title 默认为文件名，需要核实 |
| `authors`、`year`、`journal`、`doi` | 作者字符串列表、四位年份字符串、期刊全名、DOI。未知值保留空字符串或空列表 |
| `topics`、`aliases` | 主题名称和可搜索的俗称、关键词，均为字符串列表。每篇首个别名可出现在快捷搜索中 |
| `related` | 已建记录的文件相对路径。论文填 `["notes/meeting.md"]`，笔记填 `["papers/study.pdf"]` 即可往返 |
| `note` | 用一句话说明笔记、分析或汇报的内容。这些材料没有 PDF 图件要求 |
| `guide`、`review` | PDF 专用。按下文填写导读和复核记录 |

### 读者在列表里能看到什么

- `kind` 写研究方法，`heading` 写一个具体问题。中文标题通常 12–28 字。
- `lead` 用两三句话交代对象、对照和关键结果，中文通常 60–100 字。需要强调时，把一个短语原样放入 `highlight`，它在 lead 中只出现一次。
- `method` 写数据、条件和比较方式，`limit` 写一个影响结论的限制。两项都可在详情中查看。
- `claims` 中的 `phrase` 逐字摘自 lead，`items` 从 1 开始按所选证据顺序编号。比如 `[1, 3]` 指第一和第三张卡内图件，论文的原图号另填。首图必须能支持核心判断。
- `source` 选择 `observation` 实验观察、`simulation` 仿真、`synthetic` 合成信号、`theory` 理论推导、`interpretation` 作者解释、`estimate` 读图估计、`review` 综述归纳。作者解释需明确归属。
- lead 含百分比时，`percentBase` 填入其中的分母或比较基准。相同百分数也要在对应的 claim 和图件 audit 中出现。

### 每一张图怎么定位

`guide.figs` 通常含一至三项。挑图的优先顺序是主结论、独立验证、适用范围。按需复制草稿中的图件对象。比如 PDF 第 6 页的原图 3b，其 `n` 为 3，`part` 与 `panels` 均为 `"b"`，`p` 为 6。

| 字段 | 填写方法 |
| --- | --- |
| `n`、`part`、`panels` | 原图号、展示后缀、可搜索的子图字母。只讲 b 和 d 可写 `"b、d"` 与 `"bd"`。不限定时留空字符串 |
| `p`、`caption` | PDF 实际页序及图号后紧跟的几个词，包含开头的 (a) 等标记。必须能匹配该页行首的 Fig.、Figure 或图加编号 |
| `cropAt720` | 页面等比渲染到 720 像素宽后，从左上角起算的四个整数，顺序为左、上、右、下。大图与缩略图从同一范围提取 |
| `title`、`focus`、`read`、`caution` | 图下短句、打开图后要回答的问题、读图方法和证据限制 |
| `basis`、`sect` | 证据类型和章节或公式位置，如“仿真数据”“第 3 节” |
| `refs` | 正文依据数组。每项含实际页序 `page` 与对应的可匹配短语 `anchor`。正文依据和图件可位于不同页 |
| `audit` | 复核笔记。写下曲线颜色、单位、对照、关键数值及其出处。与原文短语、复核意见一起保留在个人 JSON 内 |

要看第 6 页的文字及坐标参考图，可在资料目录中执行以下命令。第二条命令会在当前目录生成 `page-6.png`，请使用未占用的文件名。

```sh
pdftotext -f 6 -l 6 -raw -enc UTF-8 "papers/study.pdf" -
pdftoppm -f 6 -l 6 -singlefile -scale-to-x 720 -scale-to-y -1 -png "papers/study.pdf" page-6
```

遇到表格、公式或章节，可以用 `n: 0`、空的 part 和 panels，并另填 `label`，如“表 II”“式（15）”“第 4 节”。caption 改填所选位置的可定位短语。扫描件、文字顺序异常或非标准图注可能无法通过校验。此时请保留待核记录并检查文字层，不要编造定位。

## 3　先复核，再生成

```sh
python skills/local-paper-nav/scripts/cards.py proof --root "../MyLibrary"
```

打开资料目录中的 `paper-nav.proof.html`。对照实际 PDF，逐图检查裁图范围和页码、坐标单位、图例和色条、结论方向、样本、条件和限制。对照正文再次独立复述，尤其要分清测得的结果与作者提出的解释。修订任何结论或裁图后都应重新生成并核实。

在每份 PDF 记录的 `review` 中填写实际复核方式 `reviewer`、这篇最容易误读之处及核对结论 `finding`。最后把刚才 proof 打印的该篇内容指纹填入 `digest`。这里用的是卡片指纹，和原始 PDF 的 sha256 分开。请勿自动批量签收。指纹能发现已复核内容发生变化，不能替读者判断物理解释。

```sh
python skills/local-paper-nav/scripts/cards.py check --root "../MyLibrary"
python skills/local-paper-nav/scripts/cards.py build --root "../MyLibrary"
```

- `check` 校验记录、原文定位和复核状态。每次都读取该资料目录下 `paper-nav.cards/` 的所有 JSON。少量记录先独立试做，可以减少返工。
- `build` 通过同一套检查后渲染图件，再更新 `paper-nav.html`。检查失败时上次成功生成的页面仍会保留。工作中的草稿和成稿分开存放。
- 打开成稿，试搜“作者姓氏 图号”，查看大图、原图页与正文页，再从论文点进笔记。有些 PDF 阅读器会忽略 `#page=`，可用显示的文件页序手动定位。
- 新增文件只需为它生成草稿，已复核记录可复用。工具会重新检查当前资料库。移除或改名时同步更新引用路径。缩略图和大图按内容存放，旧图件不会自动删除。
- 个人版本请留在本地。迁移时带上 HTML、原文件、`paper-nav.assets/` 和 `paper-nav.cards/`，保留相对目录。收藏和最近打开记录另行从侧栏导出。使用助手或向别人分享前确认资料的权限。

## English workflow

Open the repository's `index.html` for the fictional demo. Follow the commands above with Python 3.10+ and the Poppler utilities on PATH to create your own library. The Python tool has no third-party Python packages. Keep the private library outside this repository.

1. Run `draft --root "../MyLibrary" --file "papers/study.pdf"` using `skills/local-paper-nav/scripts/cards.py`. Repeat for a note or slide deck. Supported formats are PDF, Markdown, HTML and PPTX. Paths use forward slashes relative to the library root. Add cross-links in `related` on both sides. Use `copies` only for identical files.
2. Edit the generated UTF-8 records in `paper-nav.cards/`. Confirm authors and title, add search aliases, write a specific headline and put the result and conditions in the lead. Preserve the original figure numbers. Use one to three sources per paper and link claims to their **one-based positions** in the evidence list. See [the synthetic fixture](../../../tests/test_cards.py) for a filled example.
3. Record each physical PDF page including covers. Use a caption prefix directly after the figure number and body-text anchors with page numbers. Crop coordinates are left, top, right and bottom on a page rendered 720 pixels wide. Use `n=0` and a descriptive label such as `Table II` for other evidence. The script supports standard numbered captions in text-readable PDFs. It does not run OCR.
4. Run `proof`. Open `paper-nav.proof.html`, inspect every crop against the full page, and recheck the claims against the text. Record the reviewer type and a specific finding. Copy the digest printed for that reviewed record into its review field. A matching digest detects edits after review. It says nothing about scientific validity.
5. Run `check` and `build`. Open `paper-nav.html` beside the original documents. Keep `paper-nav.assets/` and the records with the library. Export browser reading history separately. If you copied the skill elsewhere, pass `--template` with the absolute path to the trusted public demo for proof and build. The command-line tools operate locally. Check the privacy settings of any AI assistant you choose to use.
