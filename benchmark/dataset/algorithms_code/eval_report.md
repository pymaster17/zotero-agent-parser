# Benchmark Evaluation Report: Category 3 (`algorithms_code`)

**Category Focus**: 算法伪代码与代码块（Algorithm 浮动体、含缩进/数学符号的伪代码、Python 代码块、含特殊控制 Token 与花括号的 Prompt 模板、LLM Agent 运行日志）。  
**Evaluator**: Dataset Collector & Visual Evaluator for Category 3  
**Samples Evaluated**: `algo_01` ~ `algo_05`  
**Models Evaluated**:
1. `mineru-vlm` (MinerU 云端 v4 API - VLM 模式，默认启用 `is_ocr: true`)
2. `mineru-pipeline` (MinerU 云端 v4 API - Pipeline 级联模式，启用 `is_ocr: true`)
3. `paddle-vl-1.5` (百度飞桨星河 API - PaddleOCR-VL-1.5)
4. `paddle-vl-1.6` (百度飞桨星河 API - PaddleOCR-VL-1.6)
5. `paddle-structure-v3` (百度飞桨星河 API - PP-StructureV3 传统级联产线)

---

## 1. Executive Summary & Score Matrix

In this category, models are evaluated on their ability to:
1. **Recognize & Preserve Code/Algorithm Blocks as Text** (rather than lazily taking an image screenshot `![](...)` or hallucinating an HTML `<table>`).
2. **Preserve Exact Token & Code Syntax** (preserving special LLM delimiters `<|im_start|>`, `<|voice|>`, `{{...}}`, maintaining valid Python syntax without corrupting `*` to `<sub>*</sub>`, and rendering LaTeX math inside pseudocode).
3. **Handle Two-Column Reading Order & Algorithm Floats** (reconnecting sentences interrupted by algorithm boxes across two columns).

### Overall Score Matrix (0 – 10 Scale)

| Model | `algo_01`<br>Prompt Tokens | `algo_02`<br>Algo + Python | `algo_03`<br>2-Col Algo Float | `algo_04`<br>Agent Trace | `algo_05`<br>Prompt Box | **Average Score** | **Overall Rank** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`mineru-vlm`** | 4.5 | **9.5** | **9.5** | **9.5** | 3.0 | **7.20** | **#1** 🥇 |
| **`mineru-pipeline`** | 5.5 | 5.5 | 7.0 | 8.0 | 3.0 | **5.80** | **#2** 🥈 |
| **`paddle-vl-1.5`** | 5.0 | 8.0 | 6.0 | 3.0 | 3.0 | **5.00** | **#3** 🥉 |
| **`paddle-vl-1.6`** | 3.5 | 8.0 | 6.5 | 3.0 | 3.0 | **4.80** | **#4** |
| **`paddle-structure-v3`** | **7.0** | 2.0 | 3.0 | 2.0 | 3.0 | **3.40** | **#5** |

---

## 2. Key Benchmark Insights & Architectural Findings

### 🚨 Major Finding 1: The "Bordered Prompt Float" Blindspot (100% Failure on `algo_05`)
In modern LLM and multimodal papers, authors frequently place system prompts, JSON schemas, and agent templates inside bordered floats styled with `\begin{figure}` and rounded rectangular colored boxes (e.g. `tcolorbox`).  
- In **`algo_05`** (*Qwen-Image Technical Report*, Figure 12), **100% of all models failed to OCR the prompt text**. All models classified the bounding box as a graphic image, resulting in an image screenshot fallback (`![](...)`).
- In **`algo_01`** (*Fish Audio Drama 3*), Figure 10 was also cropped as an image by both MinerU models, losing 50% of the prompt content on that page.
- In **`algo_04`** (*Melo*), Figure 4 (the agent reflection trace) was cropped as an image by both Paddle-VL models.

> **Takeaway**: If a code or prompt block is enclosed in a figure border with a caption like `Figure X: Example prompt...`, existing layout detectors overwhelmingly label it as `figure/illustration` and route it to the image cropper before text OCR is ever executed.

---

### ⚡ Major Finding 2: Code Syntax Handling Across Models
- **`mineru-pipeline` (with `is_ocr: true`)**:
  - **Fixed the asterisk corruption bug**: Unlike earlier pipeline runs where multiplication `*` was converted into HTML `<sub>*</sub>`, asterisks and double asterisks are now correctly preserved (`* hop_length`, `v_in_f * dt`, `**model.stft_kwargs`).
  - **Remaining quirks**: Docstring quotes `'''` are still transcribed as `111`, code block language identifier is misidentified as `diff`, raw line numbers (`2`, `8 batch_size`) remain embedded in code lines, and variable names are occasionally cast into LaTeX math (`$( z \_ { \mathrm { - } } \mathrm { i n \_ f } )$`).
- **`paddle-structure-v3`**: Suffered catastrophic OCR hallucination on code lines 9–11 of `algo_02`, turning `noise_in_f = torch.randn(...)` into `6t msasrs \n OI s stops pom = s ur so \n 1aec.reeeeererereaeeaeerrm`.
- **`mineru-vlm`**: The **gold standard** for code extraction: accurately stripped line numbers, maintained correct indentation, and wrapped Python code in clean, syntax-valid ````python ```` code blocks.

---

### 🧠 Major Finding 3: Two-Column Float Reconnection & Reading Order
In `algo_03` (*CoMelSinger*), the text at the bottom of the left column ("...which leverages masked acoustic modeling") continues at the top of the right column below Algorithm 1 ("for non-autoregressive generation...").
- **`mineru-vlm`** and **`mineru-pipeline`** demonstrated human-level layout comprehension: both detected that `Algorithm 1` is a floating entity, moved it out of the text stream into an algorithm container, and stitched the split sentence back together seamlessly.
- **`paddle-vl-1.5`**, **`paddle-vl-1.6`**, and **`paddle-structure-v3`** all blindly followed naive geometric scanning, inserting the 25 lines of `Algorithm 1` directly inside the middle of the broken sentence.

---

## 3. Sample-by-Sample Detailed Evaluation

### Sample `algo_01`: *Fish Audio Drama 3* (p.27) — Special Token Prompts & Templates

*Challenges: Two prompt listing floats (Figure 9 and Figure 10) featuring special control tokens (`<|im_start|>`, `<|audio_separator|>`, `<|voice|>`, `<|endofturn|>`), double curly braces templating (`{{...}}`), and prompt discussion text.*

#### Model Performance Breakdown
- **`mineru-vlm` (Score: 4.5/10)**:
  - Figure 9 was extracted as ````handlebars ````. However, it hallucinated a non-existent token:
    ```handlebars
    <|im_start|> Dominant
    <|im_start|>system
    ```
    and omitted the final closing `<|im_end|>` tag after `{{line 3}}`.
  - Figure 10 was completely dropped as a cropped image: `![](mineru-vlm_images/4160a4afb91450c5cd2a0f0e2b2925d992ac2eb9e4d7a26822f340f3240214b3.jpg)`.
  - Body text formatting is clean with proper token representation.
- **`mineru-pipeline` (Score: 5.5/10)**:
  - Figure 9 was extracted in ````handlebars ```` without the `Dominant` hallucination. One minor typo occurred on line 22 (`{{1ine_3}}` instead of `{{line 3}}`).
  - Figure 10 was also dropped as a cropped image `![](mineru-pipeline_images/7a52f9d44031fe9421173cd41fc77d30b18eba5d251ed0c2ce18d022d6e59564.jpg)`.
- **`paddle-vl-1.5` (Score: 5.0/10)**:
  - Extracted **both** Figure 9 and Figure 10 as text (no image crop!). Not wrapped in code blocks.
  - Missing delimiter pipes: `<im_start>system`; missing braces: `<|voice|>{line 1}}`; corrupted delimiters in Fig 10: `<|voice|>{"It was late"}><|im_end|>`.
- **`paddle-vl-1.6` (Score: 3.5/10)**:
  - Extracted both figures as text, but suffered severe token corruption: `<lim_start|>`, `<lim_end|>`, and unprintable glyphs: `<voice|ʄ{|"and the hall was empty."}<lim_end|>`.
- **`paddle-structure-v3` (Score: 7.0/10)**:
  - **Best model on this sample**. Extracted both Figure 9 and Figure 10 completely as text without dropping either as an image.
  - Highest token fidelity: accurately kept `<|im_start|>system`, `<|im_start|>user`, `<|im_start|>assistant`, `<|audio_separator|>`, and `{{"It was late"}}` with double brackets.

---

### Sample `algo_02`: *RFWAVE* (p.31) — Dual Algorithm 2 Float + Numbered Python Code Listing

*Challenges: Dual algorithm presentation on a single page: formal LaTeX Algorithm 2 box with Require/Ensure/math loops alongside a shaded Python implementation block with line numbers 1–31, docstrings, and PyTorch functions.*

#### Model Performance Breakdown
- **`mineru-vlm` (Score: 9.5/10)**:
  - **Gold Standard Execution**.
  - Algorithm 2 is wrapped in `<div class="mineru-algorithm">` with pristine LaTeX math (`$X_0 \sim \mathcal{N}(0,1)^{[d,F]}$`, `$X_t^{\mathrm{f}} \leftarrow X_0$`, `$\text{ISTFT}(X_1)$`).
  - Python code is converted into a clean ````python ```` block: stripped all line numbers 1–31, preserved 4-space indentation, docstrings formatted with `'''`, and valid PyTorch API calls (`torch.randn`, `torch.repeat_interleave`, `torch.istft`).
- **`mineru-pipeline` (Score: 5.5/10)**:
  - Correctly preserved multiplication asterisks `*` and `**` (fixing the prior `<sub>*</sub>` subscript bug).
  - Docstring quotes `'''` read as `111`, code block fenced as ````diff ````, and line numbers remain embedded in code.
- **`paddle-vl-1.5` (Score: 8.0/10)** & **`paddle-vl-1.6` (Score: 8.0/10)**:
  - Very clean text and formula extraction. Stripped line numbers from Python code and preserved correct 4-space indentation.
  - Lost points only because they failed to wrap the Python code in a code fence (rendered as plain text).
- **`paddle-structure-v3` (Score: 2.0/10)**:
  - Algorithm 2 math degraded to raw ASCII.
  - Python code suffered catastrophic OCR garble on lines 9–11 (`6t msasrs`, `OI s stops pom = s ur so`, `1aec.reeeeererereaeeaeerrm`).

---

### Sample `algo_03`: *CoMelSinger* (p.7) — Two-Column 25-Line Algorithm Float with Section Headers

*Challenges: Two-column layout where the entire right column hosts Algorithm 1 (25 steps, bold sub-headers: Forward pass, Contrastive losses, Mask prediction, Total loss, vector math). The left column contains display math (8) and (9), and a sentence spanning across columns across the algorithm.*

#### Model Performance Breakdown
- **`mineru-vlm` (Score: 9.5/10)**:
  - **Flawless Layout Reading Order**: Reconnected the split sentence across the two columns:
    > "...which leverages masked acoustic modeling **for non-autoregressive generation. The training objective for the S2A model comprises three components...**"
  - Algorithm 1 is neatly floated into `<div class="mineru-algorithm">`, with all 25 numbered steps, bold section headers, and precise LaTeX math ($\hat{\mathbf{g}}^a \leftarrow \text{AvgPool}(\mathbf{g}^a)$, $\theta \leftarrow \theta - \eta \cdot \nabla_\theta \mathcal{L}$).
  - Display equations (8) and (9) cleanly rendered with tags `\tag{8}`, `\tag{9}`.
- **`mineru-pipeline` (Score: 7.0/10)**:
  - Reconnected the split sentence correctly across the columns.
  - Formatted Algorithm 1 cleanly without the awkward ````latex ```` code fence from earlier runs. Clean line 43 (`ga ← AvgPool(ga)`).
- **`paddle-vl-1.5` (Score: 6.0/10)** & **`paddle-vl-1.6` (Score: 6.5/10)**:
  - Failed reading order: split the sentence by inserting Algorithm 1 directly in the middle of "...masked acoustic modeling [Algorithm 1] for non-autoregressive generation". Plain text without code fences.
- **`paddle-structure-v3` (Score: 3.0/10)**:
  - Missing lines 4 and 5 entirely (`4:`, `5:` empty lines). Line 3 truncated. Math stripped of LaTeX (`θ←θ−·∇θL` dropped learning rate $\eta$).

---

### Sample `algo_04`: *Melo* (p.5) — Two-Column LLM Agent Reflection & Retry Trace

*Challenges: Two-column paper containing Figure 4 (an LLM agent reflection/retry execution trace with hierarchical multi-space indentation, query, plan, execute, reflect, and revised plan key-values) alongside Table 1.*

#### Model Performance Breakdown
- **`mineru-vlm` (Score: 9.5/10)**:
  - **Exemplary Agent Trace Handling**: Wrapped Figure 4 into a clean ````txt ```` code block with all indentation, multi-round plans, and diagnosis quotes preserved.
  - Perfect two-column sequencing and clean Table 1 rendering in HTML `<table>`.
- **`mineru-pipeline` (Score: 8.0/10)**:
  - Clean text extraction of the agent trace with line breaks and indentation. Fixed body text typos (`effectiveness`, `traffic`, `offline`). Clean Table 1.
- **`paddle-vl-1.5` (Score: 3.0/10)** & **`paddle-vl-1.6` (Score: 3.0/10)**:
  - **Complete Failure on Agent Trace**: Dropped Figure 4 as an image screenshot `![](paddle-vl-1.x_images/img_in_image_box_101_168_590_624.jpg)`. Zero text extracted!
- **`paddle-structure-v3` (Score: 2.0/10)**:
  - **Catastrophic Misclassification**: Misclassified Figure 4 as an HTML table (`<html><body><table>...</table>`) with 20+ empty rows (`<tr><td></td></tr>`) and fragmented sentences across random cells.

---

### Sample `algo_05`: *Qwen-Image* (p.13) — Formatted Prompt Box with Nested Markdown & JSON Block

*Challenges: Figure 12: Example of the annotation prompt used in Qwen-Image. Formatted rounded box with dark pill header, internal Markdown hierarchy (`#`, `##`), numbered steps, and embedded triple-backtick JSON code block.*

#### Model Performance Breakdown
- **All 5 models (`mineru-vlm`, `mineru-pipeline`, `paddle-vl-1.5`, `paddle-vl-1.6`, `paddle-structure-v3`) Score: 3.0/10**:
  - Dropped Figure 12 as an image screenshot (`![](...)`).
  - Layout detectors across all frameworks uniformly classified the bordered figure float as a graphic element and replaced the prompt with a screenshot.

---

## 4. Final Ranking & Model Recommendations

### 🥇 Rank 1: `mineru-vlm` (Average: 7.20 / 10)
- **Strengths**: Best-in-class code and pseudocode extraction. Only model capable of distinguishing between mathematical algorithm floats (rendered in clean LaTeX monospace divs) and executable Python code (wrapped in clean ````python ```` without line numbers). Superb two-column reading order and sentence reconnection across algorithm floats (`algo_03`). Excellent agent trace extraction (`algo_04`).
- **Weaknesses**: Prone to falling back to image screenshots when code/prompts are wrapped in bordered figures with `Figure X` captions (`algo_05` and half of `algo_01`).

### 🥈 Rank 2: `mineru-pipeline` (Average: 5.80 / 10)
- **Strengths**: Solid layout reading order and sentence reconnection. Clean table parsing. The `is_ocr: true` run properly preserves Python multiplication asterisks (`*` and `**`) and improves body text OCR quality.
- **Weaknesses**: Leaves line numbers inside code listings, misclassifies code fences as `diff`, transcribes triple-quotes as `111`, and suffers the same image fallback blindspot on bordered figure floats.

### 🥉 Rank 3: `paddle-vl-1.5` (Average: 5.00 / 10) & Rank 4: `paddle-vl-1.6` (Average: 4.80 / 10)
- **Strengths**: Capable of extracting text from algorithm boxes without mangling Python syntax (strips line numbers cleanly in `algo_02`). Does not fall back to images on raw prompt pages like `algo_01`.
- **Weaknesses**: Never wraps code or algorithms in code fences (` ``` `); breaks reading order by inserting floats into split sentences; completely gives up on prompt/agent trace floats (`algo_04` and `algo_05` dropped as images). `paddle-vl-1.6` suffered severe OCR degradation on LLM control tokens (`<lim_start|>`, unprintable Unicode artifacts).

### ❌ Rank 5: `paddle-structure-v3` (Average: 3.40 / 10)
- **Strengths**: Successfully extracted both prompt figures in `algo_01` as text with good token fidelity.
- **Weaknesses**: Catastrophic OCR failures on Python code (`algo_02` tensor lines turned to garbage); hallucinated agent traces as broken HTML tables with empty rows (`algo_04`); dropped lines and math formatting in algorithms (`algo_03`). Not recommended for technical papers with code or algorithms.
