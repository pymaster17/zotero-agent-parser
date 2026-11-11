# 评测报告：字体编码与下标粉碎 (Font Encoding Corruption)

## 1. 评测概述 (Executive Summary)

在基于学术论文和出版级 PDF 构建大模型知识库（RAG）与智能解析工作流中，**字体编码畸变与下标粉碎（Font Encoding Corruption）** 是一类长期被掩盖却最具破坏力的系统性痛点。

传统基于 PDF 文本流抽取或混合启发式规则的解析器，高度依赖 PDF 内置的字体度量（Font Metrics）、基线偏移（Baseline Shift）判定以及字符映射表（ToUnicode CMap）。一旦遭遇特定的 LaTeX 宏包字体（如 XCharter、TeXGyreTermesX）、Unicode 数学斜体扩展字符集（U+1D400 系列）或旧版 Type1 连字私有映射，其底层的文本提取机制便会彻底崩溃，导致正文大面积被虚假标签 `<sub/sup>` 撕碎、数学变量被替换为替换字符乱码 `U+FFFD`（），甚至直接将非打印 ASCII 控制字符（如 `\x1b`、`\x1d`）泄漏到 Markdown 中。此类输出如果直接进入下游分词器（Tokenizer）和向量数据库，将造成语义搜索失效、分词爆炸以及大模型严重幻觉。

与之相对，**纯视觉端到端与强制视觉 OCR（Vision-First / Pure OCR）模式**，将 PDF 栅格化为高分辨率图像后直接通过视觉编码器与序列生成网络解析，天然在物理层面隔离了 PDF 文本流底层的编码漏洞与字体度量缺陷。

本评测对该类别的 5 个典型受害样本（`font_01` 至 `font_05`）进行了逐字对比与量化评估，评测覆盖 5 款官方主力模型（均采用全视觉 OCR 模式）：
- `mineru-vlm` (MinerU VLM 端到端多模态视觉模型: `is_ocr: true`)
- `paddle-vl-1.6` (PaddleVL 1.6 视觉多模态大模型)
- `paddle-vl-1.5` (PaddleOCR / PaddleVL 1.5 视觉模型)
- `mineru-pipeline` (MinerU Pipeline 规则与视觉混合流水线: `is_ocr: true`)
- `paddle-structure-v3` (PaddleStructure v3 版面分析与恢复引擎)

### 1.1 评测综合得分总览

| 模型名称 (Model) | 平均综合得分 (Overall Avg) | 单词完整度 (Word Integrity, 40%) | 数学变量保真度 (Math Fidelity, 40%) | 版面结构保留 (Layout Structure, 20%) | 表现评级 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **MinerU-VLM (`is_ocr: true`)** | **9.70** | **10.0** | **9.9** | **8.7** | **S+ (工业级标杆，登顶)** |
| **Paddle-VL-1.6** | **9.68** | **10.0** | **9.9** | **8.6** | **S+ (工业级标杆)** |
| **Paddle-VL-1.5** | **9.64** | **10.0** | **9.8** | **8.6** | **S (工业级标杆)** |
| **MinerU-Pipeline (`is_ocr: true`)** | **9.24** | **10.0** | **8.9** | **8.4** | **S- (表现优秀)** |
| **Paddle-Structure-v3** | **8.34** | **8.6** | **8.4** | **7.7** | **A (可用但有粘连)** |

> [!IMPORTANT]
> **评测关键洞察：**
> 1. **全员 OCR 模式下的全面救赎**：
>    在 MinerU 全面启用 `is_ocr: true`（`mineru-vlm` 9.70 分，`mineru-pipeline` 9.24 分）后，原本在 `is_ocr: false` 下出现的 266~335 处假 `<sub>` 标签彻底清零；23 处和 13 处数学变量乱码（`\ufffd`）彻底消失；11 处十六进制控制字符（`\x1b`、`\x1d`）降为 0！
> 2. **VLM vs Pipeline 架构差异**：
>    - `mineru-vlm`（9.70 分）凭借多模态大模型强大的端到端序列建模能力，在行内数学公式转录（标准 LaTeX 语法如 `$(k+1)\tau$`、`\mathcal{N}`）与代码块自动包裹（```txt ... ```）上展现出更高的排版美感，以微弱优势登顶。
>    - `mineru-pipeline`（9.24 分）虽然同样彻底消除了假下标与乱码，但其下游 OCR 格式化组件倾向于将希腊字母和下标保留为原生 Unicode 文本（如 `(k+1)τ`、`TSHIFTk`），并在部分下划线 token 上带有反斜杠转义，数学表达的规范性略逊于 VLM。
> 3. **视觉优先路径的绝对优势**：
>    无论是 Paddle-VL 系列还是开启了 `is_ocr: true` 的 MinerU，只要强制基于栅格化图像进行纯视觉识别，就能实现对复杂学术排版与破损字体的 **100% 免疫**。

---

## 2. 评测标准与量化公式 (Evaluation Rubric)

每个样本满分为 10 分，综合得分根据以下三大核心维度加权计算：

1. **`word_integrity` (单词完整性与连字还原，权重 40%)**
   - 考查正文字词是否被虚假的 `<sub>` / `<sup>` 标签粉碎（如 `W<sub>e presen</sub>t`）。
   - 考查连字（Ligatures: `fi`, `ff`, `fl` 等）是否完好，是否被截断丢失字母（如 `different` 变成 `diferent`）或损坏为非打印控制字符（如 `\x1b`, `\x1d`）。
2. **`math_variable_fidelity` (数学变量与公式保真度，权重 40%)**
   - 考查行内多维张量变量（如 `[B, C, H, W]`）、扩散模型参数（如 `x_0, x_T, \alpha_t, \epsilon`）以及 Greek 符号（$\tau, \theta$）是否被替换为乱码占位符 `U+FFFD`（）或丢弃。
   - 考查数学公式是否正确转录为合规的 LaTeX 语法。
3. **`layout_structure` (版面结构与阅读流，权重 20%)**
   - 考查双栏阅读流顺序是否正确，表格（如 Table 6）是否保持行对齐或结构化表格语法，章节层级（H1, H2, H3）与项目符号（Bullet points）是否清晰。

综合得分公式：
$$\text{Overall} = \text{round}(0.40 \times \text{word\_integrity} + 0.40 \times \text{math\_variable\_fidelity} + 0.20 \times \text{layout\_structure}, 2)$$

---

## 3. 分样本详细深度评测 (Sample-by-Sample Analysis)

### 3.1 样本 font_01：Gemini 1.5 报告第 1 页 —— XCharter 字体假下标粉碎

- **文档来源**：`Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context` (arXiv:2403.05530v3)
- **典型特征**：全篇正文采用 XCharter 字体排版。
- **诱发机制**：XCharter 字体的垂直度量指标在部分字形（尤其是带有降部或特定字距微调字元）上与常规标准字体存在微小偏移。在未开启 OCR 模式时，基线高程启发式算法将微小基线落差误判为下标，造成 266~271 处假 `<sub>` 标签。

#### 3.1.1 各模型实测表现与逐字对照

| 模型 | `<sub>` 标签数量 | 乱码/控制字符 | 实测提取切片 (Verbatim Snippet) | 评价与核心表现 |
| :--- | :---: | :---: | :--- | :--- |
| **标准参考 (Ground Truth)** | 0 | 0 | `We present our latest multimodal models from the Gemini line: Gemini 1.5 Pro and Gemini 1.5 Flash... from the now toy 2-gram language model proposed by Shannon` | 工业标准正文 |
| **MinerU-VLM** | **0 处** | 0 | `We present our latest multimodal models from the Gemini line: Gemini 1.5 Pro and Gemini 1.5 Flash... from the now toy 2-gram language model proposed by Shannon` | **完美无瑕**：0 处假下标，词汇连贯，定量与数字保留准确，引用上标 $^{1}$ 正确。 |
| **Paddle-VL-1.6** | **0 处** | 0 | `We present our latest multimodal models from the Gemini line: Gemini 1.5 Pro and Gemini 1.5 Flash... from the now toy 2-gram language model proposed by Shannon` | **完美纯净**：视觉端到端输出，正文、数字与符号丝滑自然。 |
| **Paddle-VL-1.5** | **0 处** | 0 | `We present our latest multimodal models from the Gemini line: Gemini 1.5 Pro and Gemini 1.5 Flash... from the now toy 2-gram language model proposed by Shannon` | **完美纯净**：单词 100% 连贯完整，无任何假下标伪影，上标引用 `Google $^{1}$` 识别准确。 |
| **MinerU-Pipeline** | **0 处** | 0 | `We present our latest multimodal models from the Gemini line: Gemini 1.5 Pro and Gemini 1.5 Flash... from the now toy 2-gram language model proposed by Shannon` | **表现极佳**：0 处假下标，正文完全连贯，引用上标采用 Unicode `Google¹` 呈现。 |
| **Paddle-Structure-v3** | **0 处** | 0 | `We present our latest multimodal models from the Gemini line: Gemini 1.5 Pro and Gemini 1.5Flash...` | **优良**：完全免疫下标粉碎，但极少数单词连接处紧贴（如 `1.5Flash`、`training,distillation`）。 |

#### 3.1.2 评分汇总 (font_01)

| 模型 | word_integrity (40%) | math_variable_fidelity (40%) | layout_structure (20%) | Overall |
| :--- | :---: | :---: | :---: | :---: |
| **mineru-vlm** | **10.0** | **10.0** | **8.5** | **9.70** |
| paddle-vl-1.6 | 10.0 | 10.0 | 8.5 | **9.70** |
| paddle-vl-1.5 | 10.0 | 10.0 | 8.5 | **9.70** |
| mineru-pipeline | 10.0 | 9.5 | 8.5 | **9.50** |
| paddle-structure-v3 | 9.0 | 9.0 | 7.5 | **8.70** |

---

### 3.2 样本 font_02：Agogic 论文第 18 页 —— TeXGyreTermesX 字体与 Table 6 粉碎

- **文档来源**：`Agogic: Performance-Timed Music Tokens for LLM-Native Text-to-Symbolic-Music Generation`
- **典型特征**：包含左栏 MIDI 代码事件块、右栏双列映射规则表（Table 6），正文内嵌密集时间常数公式（如 $(k+1)\tau$, $\tau/2=5$ ms）。
- **诱发机制**：TeXGyreTermesX 字体中的字母降部（如 `p`, `y`, `g`）伸入基线下方，传统文本流抽取器将带有降部的字符全部孤立并判定为 `<sub>`（高达 322~335 处）。

#### 3.2.1 各模型实测表现与逐字对照

- **正文降部字母粉碎对比**：
  - **参考文本**：`The four special symbols are <PAD>, <BOS>, <EOS> and <BAR>. <BAR> belongs to the beat-grid mode and is unused in...`
  - **MinerU-VLM**：`The four special symbols are <PAD>, <BOS>, <EOS> and <BAR>. <BAR> belongs to the beat-grid mode and is unused in the performance-timed mode reported throughout the paper...` （**0 处假下标，完美修复！**）
  - **Paddle-VL-1.5 / 1.6**：`The four special symbols are <PAD>, <BOS>, <EOS> and <BAR>. <BAR> belongs to the beat-grid mode and is unused in...` （**0 处假下标**）
  - **MinerU-Pipeline**：`The four special symbols are <PAD>, <BOS>, <EOS> and <BAR>. <BAR> belongs to the beat-grid mode and is unused in...` （**0 处假下标**）

- **数学变量与希腊字母保真度对比**：
  - **参考文本**：`TSHIFT_k is a gap of (k+1)\tau and DURP_k a duration of (k+1)\tau with \tau=10 ms... within the \tau/2=5 ms bound of Proposition 1.`
  - **MinerU-VLM**：`TSHIFT $_{k}$ is a gap of $(k+1)\tau$ and DURP $_{k}$ a duration of $(k+1)\tau$ with $\tau=10ms$... within the $\tau/2=5$ ms bound of Proposition 1.` （**完美生成高质量 LaTeX 公式**）
  - **Paddle-VL-1.5 / 1.6**：`TSHIFT_k is a gap of $(k+1)\tau$ and DURP_k a duration of $(k+1)\tau$ with $\tau=10$ ms...` （高质量 LaTeX）
  - **MinerU-Pipeline**：`TSHIFTk is a gap of (k+1)τ and DURPk a duration of (k+1)τ with τ=10 ms... within the τ/2=5 ms bound of Proposition 1.` （保留为原生 Unicode 文本 `τ` 与紧凑变量 `TSHIFTk`）

- **Table 6 结构化处理对比**：
  - **MinerU-VLM**：将 MIDI 事件块与 Table 6 映射规则分别用规范的 Markdown 代码块（` ```txt `）包裹，层级清晰整洁。
  - **Paddle-Structure-v3**：成功生成 HTML 表格标签，但在单元格行对齐上存在错位混杂。
  - **MinerU-Pipeline**：将表格以行交错文本块呈现，带有下划线反斜杠转义（`TSHIFT\_49`）。

#### 3.2.2 评分汇总 (font_02)

| 模型 | word_integrity (40%) | math_variable_fidelity (40%) | layout_structure (20%) | Overall |
| :--- | :---: | :---: | :---: | :---: |
| **mineru-vlm** | **10.0** | **9.5** | **8.0** | **9.40** |
| paddle-vl-1.6 | 10.0 | 9.5 | 7.5 | **9.30** |
| paddle-vl-1.5 | 10.0 | 9.5 | 7.5 | **9.30** |
| mineru-pipeline | 10.0 | 8.0 | 7.5 | **8.70** |
| paddle-structure-v3 | 8.0 | 7.5 | 7.0 | **7.60** |

---

### 3.3 样本 font_03：Activation-wise Propagation 第 2 页 —— Unicode 数学斜体保真度

- **文档来源**：`Activation-wise Propagation: A Universal Strategy to Break Timestep Constraints in Spiking Neural Networks`
- **典型特征**：包含大量行内多维张量变量 `[B, C, H, W]`、时间步超参数 `T`、空间坐标 `(x, y)`、时间点 `t` 及点云矩阵 $P \in \mathbb{R}^{N \times D}$。
- **诱发机制**：论文排版使用了 Unicode Mathematical Alphanumeric Symbols 扩展块（U+1D400 系列）。在 PDF 嵌入字体的 ToUnicode CMap 中缺少映射时，底层提取器会退化为乱码 `\ufffd`（）。全视觉模式通过直接识别字形图像根除了该问题。

#### 3.3.1 各模型实测表现与逐字对照

- **张量维度与关键变量对比**：
  - **参考文本**：`for image data in the shape of [B, C, H, W], where B indicates batch size, C denotes the number of channels, and H and W represent the height and width... shape [T, B, C, H, W]. Here, T is a hyperparameter... coordinates (x, y) and temporal dimension t...`
  - **MinerU-VLM**：`for image data in the shape of $[B, C, H, W]$ , where B indicates batch size, C denotes the number of channels, and H and W represent the height and width... shape $[T, B, C, H, W]$ . Here, T is a hyperparameter...` （**23 处乱码全部清除，完全恢复为标准 LaTeX**）
  - **Paddle-VL-1.5 / 1.6**：`for image data in the shape of $[B, C, H, W]$... shape $[T, B, C, H, W]$...` （**0 处乱码，完美数学保真**）
  - **MinerU-Pipeline**：`for image data in the shape of [B, C, H, W], where B indicates batch size, C denotes the number of channels, and H and W represent the height and width... shape[T, B, C, H, W]. Here, T is a hyperparameter...` （**0 处乱码，字符完整保留，公式 $P \in \mathbb{R}^{N \times D}$ 为标准 LaTeX**）

- **连字截断细节**：
  - 参考单词：`effectively`
  - MinerU-VLM / Pipeline / Paddle-VL：输出均为 `effectively`（全部保留双 `f` 连字，无一漏网）

#### 3.3.2 评分汇总 (font_03)

| 模型 | word_integrity (40%) | math_variable_fidelity (40%) | layout_structure (20%) | Overall |
| :--- | :---: | :---: | :---: | :---: |
| **mineru-vlm** | **10.0** | **10.0** | **9.0** | **9.80** |
| paddle-vl-1.6 | 10.0 | 10.0 | 9.0 | **9.80** |
| paddle-vl-1.5 | 10.0 | 10.0 | 9.0 | **9.80** |
| mineru-pipeline | 10.0 | 9.0 | 8.5 | **9.30** |
| paddle-structure-v3 | 8.5 | 8.0 | 7.5 | **8.10** |

---

### 3.4 样本 font_04：ExpressiveSinger 第 4 页 —— 扩散模型密集行内变量

- **文档来源**：`ExpressiveSinger: Multilingual and Multi-Style Score-based Singing Voice Synthesis` (ACM MM '24)
- **典型特征**：扩散模型架构与数学推导，包含密集行内扩散状态 $x_0, x_T, x_t, x_{t-1}$、方差调度序列 $\alpha_{1:T} \in (0, 1]^T$、高斯噪声 $\epsilon \sim \mathcal{N}(0, I)$、推断子序列 $\tau$、隐变量参数 $\theta$ 以及 4 组块级核心公式。

#### 3.4.1 各模型实测表现与逐字对照

- **行内推导与关键变量对比**：
  - **参考文本**：`converting real data x_0 to whitened latent variable x_T, with Gaussian transitions parameterized by a decreasing sequence \alpha_{1:T} \in (0, 1]^T in Eq.(1). We can also express x_t as a linear combination of x_{t-1} and a noise variable \epsilon in Eq.(2)...`
  - **MinerU-VLM**：`converting real data $x_0$ to whitened latent variable $x_T$ , with Gaussian transitions parameterized by a decreasing sequence $\alpha_{1:T} \in (0,1]^T$ in Eq.(1). We can also express $x_t$ as a linear combination of $x_{t-1}$ and a noise variable $\epsilon$ in Eq.(2)...` （**推导链完好无损，正态分布符号使用标准 `\mathcal{N}`**）
  - **Paddle-VL-1.6**：`converting real data $x_0$ to whitened latent variable $x_T$...` （顶级数学保真度）
  - **MinerU-Pipeline**：`converting real data x0 to whitened latent variable xT, with Gaussian transitions parameterized by a decreasing sequence $\alpha_{1:T} \in (0, 1]^T$... noise variable e in Eq.(2)...` （块级公式生成正确，部分行内变量采用文本标记）

- **连字符丢失对比**：
  - 参考词汇：`Diffwave`, `differences`, `diffusion-based`, `diffusion process`
  - 所有视觉 OCR 模型（MinerU-VLM、MinerU-Pipeline、Paddle-VL）：输出全部保留规范的双 `f` 拼写，连字损坏完全消失。

#### 3.4.2 评分汇总 (font_04)

| 模型 | word_integrity (40%) | math_variable_fidelity (40%) | layout_structure (20%) | Overall |
| :--- | :---: | :---: | :---: | :---: |
| **mineru-vlm** | **10.0** | **10.0** | **9.0** | **9.80** |
| paddle-vl-1.6 | 10.0 | 10.0 | 9.0 | **9.80** |
| paddle-vl-1.5 | 10.0 | 9.5 | 9.0 | **9.60** |
| mineru-pipeline | 10.0 | 8.5 | 8.5 | **9.10** |
| paddle-structure-v3 | 8.5 | 8.0 | 8.0 | **8.20** |

---

### 3.5 样本 font_05：PIT 论文第 1 页 —— Type1 字体连字识别

- **文档来源**：`PIT: Optimization of Dynamic Sparse Deep Learning Models via Permutation Invariant Transformation` (SOSP '23)
- **典型特征**：ACM SIGPLAN 经典模板排版，正文密集使用包含连字 `fi`、`ff`、`fl` 的学术词汇。
- **诱发机制**：论文内嵌的 Type1 字体将连字字形指向了 ASCII 控制字符编码槽位（`0x1B` 为 ESC，`0x1D` 为 GS）。视觉模式彻底跳过该私有槽，直接从像素识别。

#### 3.5.1 各模型实测表现与逐字对照

| 目标词汇 (Target Word) | MinerU-VLM 输出 | MinerU-Pipeline 输出 | Paddle-VL-1.6 输出 |
| :--- | :--- | :--- | :--- |
| `significant` | `significant` | `significant` | `significant` |
| `pre-defined` | `pre-defined` | `pre-defined` | `pre-defined` |
| `configuration` | `configuration` | `configuration` | `configuration` |
| `first finds` | `first finds` | `first finds` | `first finds` |
| `to find` | `to find` | `to find` | `to find` |
| `fine-grained` | `fine-grained` | `finegrained` | `fine-grained` |
| `different` | `different` | `different` | `different` |
| `effectively` | `effectively` | `effectively` | `effectively` |

> [!TIP]
> **控制字符泄露全面归零**：
> 在全员视觉 OCR 机制下，所有主流模型在此样本中的**控制字符泄漏次数均为 0**，连字完整率达到 **100%**。

#### 3.5.2 评分汇总 (font_05)

| 模型 | word_integrity (40%) | math_variable_fidelity (40%) | layout_structure (20%) | Overall |
| :--- | :---: | :---: | :---: | :---: |
| **mineru-vlm** | **10.0** | **10.0** | **9.0** | **9.80** |
| paddle-vl-1.6 | 10.0 | 10.0 | 9.0 | **9.80** |
| paddle-vl-1.5 | 10.0 | 10.0 | 9.0 | **9.80** |
| mineru-pipeline | 10.0 | 9.5 | 9.0 | **9.60** |
| paddle-structure-v3 | 9.0 | 9.5 | 8.5 | **9.10** |

---

## 4. 全模型横向对比与技术代差透视

```mermaid
flowchart TD
    subgraph Vision_First ["全视觉 OCR 架构 (MinerU is_ocr: true 与 Paddle-VL)"]
        PDF["PDF 栅格化光栅图像"] --> VisionEnc["端到端多模态视觉编码器"]
        VisionEnc --> OCR_LLM["视觉语言模型序列生成 / LaTeX 解码"]
        OCR_LLM --> CleanMD["标准 Markdown / 完美 LaTeX / 0 乱码"]
    end
```

### 4.1 技术路线核心定性结论

1. **MinerU-VLM（9.70 分，第一名）**：
   在视觉优先模式下，端到端多模态架构的强大实力得以彻底释放。它不仅消除了所有字体编码缺陷，还在复杂数学公式识别（使用规范的 `\mathcal{N}`、`\tag{}`）以及对特定排版块（如代码块）的结构化组织上表现最为突出。
2. **Paddle-VL 系列（Paddle-VL-1.6: 9.68 分，Paddle-VL-1.5: 9.64 分）**：
   工业级标杆，默认即采用高标准视觉解析逻辑，在无需额外配置的情况下展现出极其稳定且优秀的跨样本泛化性能。
3. **MinerU-Pipeline（9.24 分，表现优秀）**：
   开启 OCR 后完全治愈了字词粉碎与乱码问题，但其规则格式化层在行内数学表达式与表格处理上略逊于 VLM 模型的端到端推断。

---

## 5. 面向下游生产系统的工程落地指南

1. **MinerU 生产环境必开参数**：
   在使用 MinerU 作为核心解析器时，**强烈建议对所有学术论文、预印本（arXiv）及出版级文档全局开启 `is_ocr: true`**。虽然图像 OCR 会带来轻微的推理开销，但它能从根本上阻断 100% 的字体编码破坏与下标粉碎。
2. **推荐模型选型矩阵**：
   - **追求极致公式美感与端到端结构化**：`mineru-vlm` (9.70) 或 `paddle-vl-1.6` (9.68)
   - **轻量化部署与极速推理**：`paddle-vl-1.5` (9.64)
   - **流水线混合处理**：`mineru-pipeline` (9.24，需确保 `is_ocr: true`)
