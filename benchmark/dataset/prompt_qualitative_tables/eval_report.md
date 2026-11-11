# 带框Prompt表与定性对比表 (prompt_qualitative_tables) 评测报告

## 1. 评测概述与核心结论

本评测专门针对学术论文解析中最具挑战性的版面类型之一：**带框Prompt表与定性对比表 (prompt_qualitative_tables)**。
该类别的核心痛点在于：现代大语言模型和多模态文献中，广泛使用带有圆角矩形/直角线框的提示词框（Prompt Box）、带不同底色区分的系统提示表（Shaded System Prompt Table）、嵌入JSON示例的多级提示表、图文并排的定性能力清单、以及单元格内嵌入可视化进度条/热力图的高密度对比表。这些元素形态介于传统线框表格、代码块与纯插图之间，极其考验文档智能解析器的版面分析（Layout Analysis）与表格识别（Table Structure Recognition）能力。

评测覆盖 5 款官方主力模型（其中 `mineru-vlm` 与 `mineru-pipeline` 均为启用 `is_ocr: true` 后的最终官方基准）。

### 综合评分汇总

评分维度遵循标准权重分配：
- **文本提取完整度 (`text_extraction_completeness`, 权重 0.45)**：是否完整提取 Prompt/表格正文，抑或误判为图片 (`![](images/...)`) 造成文本 0 提取，或出现漏行丢项。
- **表格结构保真度 (`table_structure_fidelity`, 权重 0.35)**：HTML `<table>` / Markdown 结构是否清晰规范，单元格是否对齐，多行文本是否被破坏或异常拆分。
- **上下文与标题顺序 (`context_caption_order`, 权重 0.20)**：表题（如 `Table 2:`）及周围双栏正文的阅读顺序是否自然连贯。

$$ \text{Overall} = \operatorname{round}(0.45 \times \text{completeness} + 0.35 \times \text{fidelity} + 0.20 \times \text{order}, 2) $$

| 模型 (Model) | ptable_01 | ptable_02 | ptable_03 | ptable_04 | ptable_05 | 综合均分 (Average) | 排名 (Rank) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **paddle-structure-v3** | **8.43** | 7.85 | **8.05** | 7.62 | 2.50 | **6.89** | **1** |
| **paddle-vl-1.5** | 2.98 | **9.40** | 3.45 | **8.90** | 2.50 | **5.45** | **2** |
| **paddle-vl-1.6** | 2.98 | 8.88 | 3.45 | **8.90** | 2.50 | **5.34** | **3** |
| **mineru-vlm** | 2.98 | 2.50 | 3.65 | 5.62 | 2.50 | **3.45** | **4** |
| **mineru-pipeline** | 2.98 | 2.50 | 3.65 | 5.62 | 2.50 | **3.45** | **4** |

---

## 2. 关键发现与系统性失效模式

### 关键发现 1：带边框 Prompt 框被大面积误判为图片（4/5 模型在两个样本中集体沦陷）
- 在 `ptable_01` (NVSpeech Table 2，圆角线框 Prompt 表) 与 `ptable_03` (LyricWhiz Table 1，含 JSON 结构的直角线框 Prompt 表) 中，**MinerU（VLM / Pipeline 无论是否开启 OCR）** 和 **Paddle-VL（1.5 / 1.6）** 共 4 款模型**无一例外地将整个 Prompt 表识别为图片框 (`image_box`)**，并直接裁剪保存为图片（如 `![](mineru-vlm_images/f295538...jpg)`、`![](paddle-vl-1.5_images/img_in_image_box...)`）。
- **灾难性后果**：Prompt 表内部的任务定义、JSON 模版、音频标签集合（如 `[Breathing]`, `[Crying]`, `[Laughter]`）**文字全部丢失，提取完整度为 0**！
- **唯一幸存者**：**`paddle-structure-v3`** 是全场**唯一**在 `ptable_01` 和 `ptable_03` 中均成功识别出提示词内部文本的模型，其版面分析模块没有盲目以边框作为图像依据，完整保留了全部提示词内容。

### 关键发现 2：MinerU 开启 `is_ocr: true` 无法突破版面误判瓶颈
- 对比实验表明：
  - 在学术文献的复杂排版中，Prompt 表与定性表的首要瓶颈发生在**上游版面目标检测（Layout Analysis）**阶段，而非下游字符识别（OCR）阶段。
  - 由于上游版面检测器（YOLO/LayoutLM）已经把带框或带底色的 Prompt 表分类为 `figure`（插图），整块区域直接被交由图像裁剪模块存盘，**根本没有流转到 OCR 识别分支**。
  - 因此，无论是 `mineru-vlm` 还是 `mineru-pipeline`，在启用 `is_ocr: true` 后，对 `ptable_01`、`ptable_02`、`ptable_03`、`ptable_05` 中表格文本的提取依然为 **0**；在 `ptable_04` 中，依然漏掉了第 2 项要点。综合均分均固定在 **3.45**。
  - 开启 OCR 带来的收益主要体现在非表格的正文段落（如数学公式旁的变量字母 $B$ 恢复、连字符与标点校正），但对表格主体的挽救率为 0。

### 关键发现 3：带底色的系统提示表引发 MinerU 与 Paddle 的断崖式分化
- 在 `ptable_02` (VITA Table 2，跨栏三段底色 System Prompts 表) 中：
  - **MinerU 全系瘫痪**：由于表格带有绿、粉、蓝三色背景，MinerU 将其视作图例或插图，直接截成图片丢弃，整张大表正文 0 提取。
  - **Paddle-VL 系列极度出彩**：`paddle-vl-1.5` 给出了教科书般的解析结果——不仅未丢弃文字，还精准构建出语义极其清晰的 6 行 HTML `<table>`（3 个底色标题行 + 3 个完整正文单元格），得分高达 **9.40**。`paddle-vl-1.6` 亦提取了全部文字，但将视觉折行拆成了 17 行表格。

### 关键发现 4：多栏定性对比表中的漏行与拆解退化
- 在 `ptable_04` (YuE Table 2，能力分解定性表) 中：
  - **MinerU 全系严重漏行**：未将该区域识别为表格，而是降级为普通标题与文本。在提取列表时，**完全漏掉了第 2 项 `2) Modeling of Instrumental`**，直接从 1 跳到 3，造成学术要点缺失。
  - **Paddle 系列表现优秀**：Paddle-VL 1.5 和 1.6 均完整捕获全部 4 项能力要点，并构建了规整的 HTML 表格。

### 关键发现 5：热力图/带进度条数值表全军覆没（全行业共性盲区）
- 在 `ptable_05` (Wan Table 7，模型胜率对比矩阵) 中，每个单元格内部包含浅青色/浅红色的横向进度柱条。
- **评测结果**：**全场 5 款模型全部将该表格误判为 `chart_box` 或 `figure`**。表格内的胜率百分比、指标名称、总轮数等数据**全军覆没，提取文字为 0**。
- 这暴露出目前基于纯视觉对象检测的模型在面对“图表融合型表格”时的固有局限：内嵌可视化图形压倒了网格特征，导致整个表格被直接路由到图像截取分支。

---

## 3. 逐样本详细评测与深度分析

---

### Sample 01: `ptable_01` (NVSpeech p.4, Table 2)
> **样本特征**：双栏学术论文页面。左栏包含 `Table 2`（Qwen-Audio 的 Instruction Prompt，置于圆角矩形边框内）；右栏包含标准的 `Table 3`（模型对比表）与公式 (2)。

```
[原始版面 Table 2 内容片段]
Prompt for Paralinguistic Tagging:
<audio> Given an audio clip, identify the paralinguistic event from the following EVENT LABEL SET: {[Breathing], [Crying], [Laughter], ..., [Shh]}
MUST follow this template:
The paralinguistic vocalizations detected are: {[EVENT 1], [EVENT 2], ..., [EVENT N]}
OR the paralinguistic vocalization detected in the audio clip is [None].
Table 2: Instruction prompt used for Qwen-Audio.
```

#### 各模型表现分析
1. **mineru-vlm & mineru-pipeline (得分: 2.98)**
   - **Table 2 表现**：均判定为图片，输出 `![](mineru-..._images/f295538c1f1b8bc7a779b09be33f7f4fa547af4acda4fa3e44dea0941fabe1d7.jpg)` 后接标题 `Table 2: Instruction prompt used for Qwen-Audio.`。框内全部文字 0 提取。
   - **Table 3 表现**：正常识别为 4 行 5 列的 HTML `<table>`。
   - **评分**：`completeness`: 1.5, `fidelity`: 2.0, `order`: 8.0 $\to$ **2.98**。
2. **paddle-vl-1.5 & paddle-vl-1.6 (得分: 2.98)**
   - **Table 2 表现**：与 MinerU 发生完全相同的误判，识别为 `![](paddle-vl-1.5_images/img_in_image_box_106_855_585_1090.jpg)`，Prompt 文字全部丢失。
   - **Table 3 表现**：正常提取为 HTML 表格。
   - **评分**：`completeness`: 1.5, `fidelity`: 2.0, `order`: 8.0 $\to$ **2.98**。
3. **paddle-structure-v3 (得分: 8.43)**
   - **Table 2 表现**：**全场唯一成功提取出完整文本的模型**。成功输出格式化文本块，完整保留 `<audio>`、标签集合与模板结构。
   - **Table 3 缺陷**：Table 3 表格结构解析发生单元格坍塌，将第一行全部合并，下附空 `<tr><td></td></tr>`。
   - **评分**：`completeness`: 9.5, `fidelity`: 7.0, `order`: 8.5 $\to$ **8.43**。

---

### Sample 02: `ptable_02` (VITA p.6, Table 2)
> **样本特征**：单栏论文页面顶部跨栏大表 `Table 2`（System prompts for image/video/text input）。全表分为三段，分别带浅绿、浅粉、浅蓝底色条。下方紧接多级章节与单栏正文。

```
[原始版面 Table 2 结构]
Table 2: System prompts for image input, video input, and pure text input.
---------------------------------------------------------------------------------
[绿底色] System prompt for image data
You are an AI robot and your name is VITA. You are a multimodal large language model...
---------------------------------------------------------------------------------
[粉底色] System prompt for video data
You are an AI robot and your name is VITA. You are a multimodal large language model...
---------------------------------------------------------------------------------
[蓝底色] System prompt for text data
You are an AI robot and your name is VITA. You are a multimodal large language model...
```

#### 各模型表现分析
1. **mineru-vlm & mineru-pipeline (得分: 2.50)**
   - **表现**：整表被完全当作图片剪裁：
     ```markdown
     Table 2: System prompts for image input, video input, and pure text input.  
     ![](mineru-vlm_images/5fd44e08f20b552a6f5a9a4dfc2e4415d77499da51258aae440f39aa9d1ddbfa.jpg)
     Entries column of Table 1)...
     ```
     表格内的核心提示词正文多达数百词，MinerU 系列下**没有任何文字被提取出来**。mineru-pipeline 的标题行还存在拼写少空格瑕疵（`forimage`）。
   - **评分**：`completeness`: 1.0, `fidelity`: 1.0, `order`: 8.5 $\to$ **2.50**。
2. **paddle-vl-1.5 (得分: 9.40)**
   - **表现**：**本样本最佳表现**！准确识别出 6 行 HTML `<table>`（3 个底色标题行 + 3 个正文单元格），底色标题行与正文内容完美区分，且正文内部换行自然合并。
   - **评分**：`completeness`: 9.5, `fidelity`: 9.5, `order`: 9.0 $\to$ **9.40**。
3. **paddle-vl-1.6 (得分: 8.88)**
   - **表现**：完整提取了所有提示词文字，但出现了过度切分问题：将段落内的每一个视觉打印行都切成了一个 `<tr><td>`，导致表格膨胀为 17 行。
   - **评分**：`completeness`: 9.5, `fidelity`: 8.0, `order`: 9.0 $\to$ **8.88**。
4. **paddle-structure-v3 (得分: 7.85)**
   - **表现**：提取了文本，但 HTML 表格重构较乱，第一行单元格将标题与部分文本拼接在一起，并附带了大量无用的空 `<tr><td></td></tr>`。
   - **评分**：`completeness`: 9.0, `fidelity`: 6.0, `order`: 8.5 $\to$ **7.85**。

---

### Sample 03: `ptable_03` (LyricWhiz p.4, Table 1)
> **样本特征**：左栏顶部包含带外边框的 `Table 1`（GPT-4 Instruction Prompt，内含 Task、Input JSON schema、Output JSON 字段规范及 Requirements 说明）；右栏顶部包含传统三线表 `Table 2`（数据集对比）。左栏底部文字“multilingual lyric tran-”在右栏顶部“scription...”跨栏衔接。

```
[原始版面 Table 1 结构]
+-------------------------------------------------------------------------------+
| GPT-4 Instruction Prompt                                                      |
| Task: As a GPT-4 based lyrics transcription post-processor...                 |
| Input: The input is in JSON format: {"prediction_1": "line1;line2;...", ...}  |
| Output: Your output must be strictly in readable JSON format...               |
| Requirements: For the "reasons" field...                                      |
+-------------------------------------------------------------------------------+
Table 1. Instruction prompt for GPT-4 contextualized post-processing.
```

#### 各模型表现分析
1. **mineru-vlm & mineru-pipeline (得分: 3.65)**
   - **表现**：`Table 1` 在 MinerU 系列下全部被一刀切为图片，所有 JSON 定义与任务规则全部丢失。右栏 `Table 2` 正常提取为 HTML。双栏跨栏词连结（`tran-` + `scription`）被正确拼接修复。
   - **评分**：`completeness`: 2.0, `fidelity`: 3.0, `order`: 8.5 $\to$ **3.65**。
2. **paddle-vl-1.5 & paddle-vl-1.6 (得分: 3.45)**
   - **表现**：`Table 1` 同样被识别为图片框丢弃；`Table 2` 正常提取；跨栏段落拼接略显生硬，直接将 Table 2 插入在 `tran` 与 `scription` 中间。
   - **评分**：`completeness`: 2.0, `fidelity`: 3.0, `order`: 7.5 $\to$ **3.45**。
3. **paddle-structure-v3 (得分: 8.05)**
   - **表现**：**全场唯一完整提取 Table 1 Prompt 细节与 JSON 规范的模型**！不仅 Task 描述无遗漏，Input 与 Output 格式定义的键值对亦准确无误。
   - **评分**：`completeness`: 9.5, `fidelity`: 6.5, `order`: 7.5 $\to$ **8.05**。

---

### Sample 04: `ptable_04` (YuE p.12, Table 2)
> **样本特征**：双栏局部图文混排。左侧为小段落“Conditional lyrics-to-song data...”，右侧紧贴着单列定性对比表 `Table 2. Decomposition of Lyrics-to-Song Generation Capabilities`，表头为 `Essential Capabilities`，下含 4 项能力清单。随后正文从表下方穿过。

```
[原始版面 Table 2 结构]
Table 2. Decomposition of Lyrics-to-Song Generation Capabilities
---------------------------------------------------------------------------------
Essential Capabilities
---------------------------------------------------------------------------------
1) Modeling of Human Vocal
2) Modeling of Instrumental
3) Joint Modeling of Vocal and Instrumental
4) Aligning Cross-Modal/Same-Modal Controls (lyrics, style, structure, in-context learning)
---------------------------------------------------------------------------------
```

#### 各模型表现分析
1. **mineru-vlm & mineru-pipeline (得分: 5.62)**
   - **重大缺陷**：MinerU 均未识别出表格，而是降解为 Markdown 二级标题 `## Essential Capabilities`。在提取列表时，**均致命性地漏掉了第 2 项**：
     ```markdown
     ## Essential Capabilities
     1) Modeling of Human Vocal
     3) Joint Modeling of Vocal and Instrumental
     4) Aligning Cross-Modal/Same-Modal Controls (lyrics, style, structure, in-context learning)
     ```
     `2) Modeling of Instrumental` 完全失踪。此外，表格打断了正文的完整句子。mineru-pipeline 还在正文中引入了 OCR 瑕疵字符（`indicātors`、`<S0A>`）。
   - **评分**：`completeness`: 6.5, `fidelity`: 4.0, `order`: 6.5 $\to$ **5.62**。
2. **paddle-vl-1.5 & paddle-vl-1.6 (得分: 8.90)**
   - **表现**：结构化能力极佳。准确识别出 1 列 5 行的完整 HTML 表格，全部 4 项要素 100% 还原，无文字遗漏。
   - **评分**：`completeness`: 9.5, `fidelity`: 9.5, `order`: 6.5 $\to$ **8.90**。
3. **paddle-structure-v3 (得分: 7.62)**
   - **表现**：文本无遗漏，但发生了严重的单元格粘连：将前 3 项合并在同一个 `<td>` 中，结构还原度受损。
   - **评分**：`completeness`: 9.0, `fidelity`: 6.5, `order`: 6.5 $\to$ **7.62**。

---

### Sample 05: `ptable_05` (Wan p.30, Table 7)
> **样本特征**：大模型视频生成评测的典型胜率热力图表格。5 列指标（CN-TopA ~ CN-TopD, All Rounds），4 行维度。每个单元格内均绘制有水平青色长条（负值绘制红色长条）表示胜率差异。

```
[原始版面 Table 7 结构]
|                 | CN-TopA | CN-TopB | CN-TopC | CN-TopD | All Rounds |
| Visual Quality  | [bar] 29.2% | [bar] 60.8% | [bar] 24.6% | [bar] 55.6% | 896 |
| Motion Quality  | [bar] 21.7% | [bar] 21.7% | [bar] 32.5% | [bar] 67.0% | 890 |
| Matching        | [bar] -4.2% | [bar] 35.0% | [bar] 51.7% | [bar] 72.2% | 896 |
| Overall Ranking | [bar] 10.8% | [bar] 47.5% | [bar] 50.8% | [bar] 81.6% | 890 |
Table 7: Win rate gap of I2V models...
```

#### 各模型表现分析
1. **所有 5 款模型集体沦陷 (得分: 2.50)**
   - **mineru-vlm & mineru-pipeline**：均截取为图片输出。Table 7 内部数据提取率为 0。
   - **paddle-vl-1.5 & paddle-vl-1.6 & paddle-structure-v3**：均判定为 `img_in_chart_box` 截图丢弃。
   - **评分**：全场 5 款模型一致获得：`completeness`: 1.0, `fidelity`: 1.0, `order`: 8.5 $\to$ **2.50**。

---

## 4. 模型综合架构对比与选型建议

| 评估维度 | MinerU (VLM / Pipeline，开启 OCR) | Paddle-VL (1.5 / 1.6) | Paddle-Structure-v3 |
| :--- | :--- | :--- | :--- |
| **带框Prompt表识别率** | **0% (全裁为图片)** | **0% (全裁为图片)** | **100% (全部提取正文)** |
| **带底色大表结构化** | **0% (全裁为图片)** | **极优 (9.4 分高保真 HTML)** | **良好 (文字完整，表格略松散)** |
| **定性长文本表/列表** | **较差 (丢行、结构退化)** | **极优 (完整提取，表格结构完美)** | **良好 (文字完整，单元格粘连)** |
| **热力图/色彩柱数值表** | **0% (识别为图)** | **0% (识别为图)** | **0% (识别为图)** |
| **双栏上下文与拼接** | **优秀 (段落拼接平滑)** | **良好 (跨栏截断插入稍突兀)** | **良好 (跨栏截断插入稍突兀)** |

### 架构洞察与工程建议

1. **`is_ocr: true` 的局限性与真正瓶颈**：
   - 实验明确证实：**在提示词框与定性表格解析上，单纯启用下游 OCR 无法解决版面误判问题**。
   - 因为当上游目标检测器（YOLO）将目标区域的置信度判定偏向 `figure/chart` 时，该区域直接绕过了所有文本识别流程。
   - **工程建议**：必须在版面分析的分类层引入**文本密度启发式重路由（Heuristic Re-routing）**：凡是检测为图片但周围有 `Table X` 标题，或其内部包含明显文本行结构的区域，强制切入 OCR 识别分支，杜绝“截图自保”。

2. **多模型互补集成策略**：
   - 若解析包含大模型 Prompt 模板的论文，**首选 `paddle-structure-v3`** 以防止核心提示词丢失；
   - 若解析常规学术论文中的复杂对比大表、定性清单，**首选 `paddle-vl-1.5`**；
   - 现阶段 MinerU（无论是否开启 OCR）均不适合单独承担带框 Prompt 表与复杂底色表的提取任务。
