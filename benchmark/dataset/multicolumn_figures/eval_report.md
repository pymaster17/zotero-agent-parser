# Visual & Structural Evaluation Report: Category 4 (`multicolumn_figures`)

This report provides a comprehensive, systematic benchmark evaluation of the five official PDF/document parsing models on Category 4: **`multicolumn_figures`** (two-column / multi-column complex figure-text interleave: multi-panel subfigures, architecture diagrams, column-width figures, math equations, and column-constrained tables).

> **Configuration Note**: In accordance with the benchmark protocol, both MinerU models (`mineru-vlm` and `mineru-pipeline`) are evaluated in their official **`is_ocr: true`** configuration across all samples.

---

## 1. Executive Summary & Model Rankings

| Rank | Model | `fig_01` | `fig_02` | `fig_03` | `fig_04` | `fig_05` | Average Score | Key Characteristics & Verdict |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **1** | **`mineru-vlm`** | **9.5** | **9.5** | **9.5** | **9.5** | 8.0 | **9.20** | **Best Overall**. Unrivalled fine-grained subfigure decomposition (cleanly cropped all 17 subfigures in `fig_02` and all 9 in `fig_03`), flawless LaTeX math tagging (`\tag{N}`), and perfect column-constrained HTML table parsing. Minor flaw in reading order placement of Fig 5 in `fig_05`. |
| **2** | **`mineru-pipeline`** | 8.5 | **9.5** | 8.0 | **9.5** | 8.0 | **8.70** | **Runner-up**. Strong subfigure decomposition and clean figure cropping. Deducted for an HTML table row-merging bug in `fig_03` Table 2 and inserting figures between cross-column split sentences. |
| **3** | **`paddle-vl-1.5`** | 8.5 | 4.5 | **9.5** | 9.0 | **9.5** | **8.20** | **Top Reader on Asymmetric Layouts, Fragile on Side-by-Side Subfigures**. Outstanding on `fig_05` and `fig_03` with seamless cross-column sentence merging and beautiful table formatting. Suffered a catastrophic reading-order scramble across columns in `fig_02`. |
| **3** | **`paddle-vl-1.6`** | 8.5 | 4.5 | **9.5** | 9.0 | **9.5** | **8.20** | **Virtually Identical to 1.5**. Delivers identical high-accuracy reading order on `fig_05` and table parsing on `fig_03`, but inherits the exact same cross-column scrambling flaw on `fig_02`. |
| **5** | **`paddle-structure-v3`** | 6.0 | 2.0 | 4.0 | 8.0 | 4.0 | **4.80** | **Severe Structural & OCR Degradation**. Completely dropped 16 subfigures in `fig_02`, collapsed Table 2 in `fig_03` into an unusable matrix, and hallucinated repetitive OCR garbage in `fig_05`. Only handled standard span-2 figures (`fig_04`) passably. |

---

## 2. Benchmark Samples Overview

| Sample ID | Attachment Key | Page | Source Paper | Challenging Layout Characteristics |
|:---|:---:|:---:|:---|:---|
| **`fig_01`** | `5FUIUHVS` | 2 | *Yang et al., Speech Representation Disentanglement with Adversarial Mutual Information Learning...* | Symmetric dual-column independent figures at column tops (Fig 1 on left, Fig 2 on right) with individual column-width captions, followed by two columns of dense text and 7 numbered equations `(1)`–`(7)`. |
| **`fig_02`** | `5RA5D7FA` | 3 | *Latent Space Regularization for Explicit Control of Musical Attributes* | Two side-by-side 8-panel subfigure grids (Fig 1 & Fig 2, total 16 subplots `(a)`–`(h)`) at column tops, plus an embedded musical score figure (Fig 3) in the right column, wrapped by two-column text and bottom footnotes. |
| **`fig_03`** | `75VA93HX` | 5 | *Ren et al., Revisiting Over-Smoothness in Text to Speech* | Two stacked cross-column multi-panel figures (Fig 4 with 4 subgraphs + Fig 5 with 5 spectrograms) spanning full width, followed by a two-column layout embedding a single-column formatted data table (Table 2). |
| **`fig_04`** | `389G3CIB` | 3 | *Cao et al., Spiking Denoising Diffusion Probabilistic Models* | Cross-column multi-module neural architecture diagram (Spiking DDPM & Spiking U-Net) with dense internal labels, formulas, and visual icons, followed by two-column text and differential equations. |
| **`fig_05`** | `7YPR5QKN` | 6 | *Kim et al., Audio Super-Resolution With Robust Speech Representation Learning...* | Asymmetric multi-figure column placement: left column embeds Fig 3 and a 4-panel subfigure grid (Fig 4 `(a)`–`(d)`), while right column embeds Fig 5, each with separate column captions interleaved with dense two-column evaluation text. |

---

## 3. Detailed Per-Sample Evaluations

### 3.1. Sample `fig_01` (`5FUIUHVS`, Page 2)
**Layout Archetype**: Symmetric Dual-Column Top Figures + 7 Numbered Equations.
* Visual Layout: Column 1 top contains Figure 1 (Framework) with a 4-line caption. Column 2 top contains Figure 2 (Architecture) with a 1-line caption. Column 1 text ends at the bottom with "...the output of $D_p$ tries to reconstruct the", which flows directly to the top of Column 2 below Figure 2: "input normalized pitch contour $P$. Decoders are jointly trained...". The page contains 7 display equations.

#### Model Comparison & Concrete Markdown Evidence
- **`mineru-vlm` (9.5/10)**:
  - **Figure & Caption**: Cleanly isolates Fig 1 and Fig 2 as single-column images with correctly paired captions.
  - **Reading Flow**: Reconstructed the cross-column sentence flow contiguously:
    ```markdown
    During training, the output of $D_{s}$ tries to reconstruct the input spectrogram $S$ , the output of $D_{p}$ tries to reconstruct the input normalized pitch contour P. Decoders are jointly trained with encoders by minimizing the reconstruction losses:

    ![](mineru-vlm_images/4f2d20021330c6190cd2a1bb069783d61c40377ee56a639de4cf7afa7fe9d0c0.jpg)  
    Figure 2: The architecture of proposed model.
    ```
    Placing Figure 2 right after the logical sentence break preserved semantic continuity.
  - **Math**: Impeccable LaTeX formulas with explicit equation tags `\tag{1}` through `\tag{7}`.
- **`mineru-pipeline` (8.5/10)**:
  - Both figures cropped cleanly. However, it inserted Figure 2 right into the middle of the broken sentence:
    ```markdown
    During training, the output of $D _ { s }$ tries to reconstruct the input spectrogram S, the output of $D _ { p }$ tries to reconstruct the

    ![](mineru-pipeline_images/951f4b8322ee3d8a27d974ce90237ce22a57bf9b89686829317b86ea445f90db.jpg)  
    Figure 2: The architecture of proposed model.

    input normalized pitch contour P. Decoders are jointly trained with encoders...
    ```
- **`paddle-vl-1.5` & `paddle-vl-1.6` (8.5/10)**:
  - Both figures cropped cleanly. Both broke the sentence across Figure 2 in the same way as `mineru-pipeline`.
  - LaTeX equations are clean using `\begin{aligned}`, but equation number tags `(1)`–`(7)` were omitted.
- **`paddle-structure-v3` (6.0/10)**:
  - Retained the images, but exhibited heavy OCR errors in math and text: `"$\pmb{Z}_{\tau}$"` instead of $\pmb{Z}_r$, `"timber"` instead of timbre, and noisy hallucinated symbols `"$\widehat{\mathcal{I}}(\{\dot{\dot{\mathbf{Z}}}_{r},\widehat{\dot{\mathbf{Z}}}_{p},\widehat{\dot{\mathbf{Z}_{c}}}\},\dot{u})$"`.

---

### 3.2. Sample `fig_02` (`5RA5D7FA`, Page 3)
**Layout Archetype**: Dual 8-Panel Subfigure Grids + Embedded Sheet Music + Footnotes.
* Visual Layout: Fig 1 (left column top) has 8 subplots `(a)`–`(h)`. Fig 2 (right column top) has 8 subplots `(a)`–`(h)`. Fig 3 (right column middle) has a 3-stave musical score. Wrapped by Section 3 Experiments (left), Section 4 Conclusion (right), and a bottom footnote.

#### Model Comparison & Concrete Markdown Evidence
- **`mineru-vlm` & `mineru-pipeline` (9.5/10)**:
  - **Subfigure Mastery**: Detected and cleanly cropped **all 17 individual subfigures/figures**!
    - Figure 1: 8 individual crops, each mapped to `(a) RHY` .. `(h) Base`, followed by Figure 1 caption.
    - Column 1 body text: Section 3 Experiments runs completely and cleanly.
    - Figure 2: 8 individual crops, each mapped to `(a) RHY` .. `(h) Base`, followed by Figure 2 caption.
    - Figure 3: Sharp crop of the 3-stave musical score, followed by Figure 3 caption.
    - Column 2 body text: Completes Section 3 and Section 4 Conclusion with footnote reference.
  - Clean subcaption typography (`$1^{st}$`, `$3^{rd}$`).
- **`paddle-vl-1.5` & `paddle-vl-1.6` (4.5/10)**:
  - **Catastrophic Cross-Column Interleaving**: Both models detected 17 images, but completely scrambled the spatial reading order across columns. Subplots of Fig 1 and Fig 2 were interleaved alternately:
    ```markdown
    ![](paddle-vl-1.5_images/img_in_image_box_121_153_229_233.jpg)
    (a) RHY
    ...
    ![](paddle-vl-1.5_images/img_in_image_box_135_291_209_353.jpg)
    (e) RHY
    (c) RHY-PR
    ...
    ### 3. Experiments
    Experiments were conducted...
    Figure 1. Attribute distribution for latent vectors...
    All models achieved a low NLL loss...
    Attribute surface maps obtained by decoding latent vectors...
    (b) PR
    ...
    Figure 2. Attribute surface maps for decoded latent vectors...
    ```
    Figure 1's caption was pushed 2 paragraphs deep into Section 3 text, while Fig 2 subplots were chopped across body text.
- **`paddle-structure-v3` (2.0/10)**:
  - **Catastrophic Drop**: Completely DROPPED Figure 1 (0/8 subplots) and Figure 2 (0/8 subplots). Only Figure 3 (musical score) was kept. Figure 1 caption appears orphaned at the top with no image. Total collapse on multi-panel subfigures.

---

### 3.3. Sample `fig_03` (`75VA93HX`, Page 5)
**Layout Archetype**: Consecutive Span-2 Multi-Panel Figures + Column-Constrained Formatted Table.
* Visual Layout: Fig 4 spans both columns with 4 decoder subgraphs `(a)`–`(d)`. Fig 5 spans both columns with 5 spectrograms `(a)`–`(e)`. Bottom left column embeds Table 2 (6 rows x 3 columns) with bold scores.

#### Model Comparison & Concrete Markdown Evidence
- **`mineru-vlm` (9.5/10)**:
  - **Subfigures**: All 4 subgraphs in Fig 4 and all 5 spectrograms in Fig 5 cropped individually and cleanly paired with subcaptions and full captions.
  - **Table 2**: Flawless HTML table extraction with all 6 rows and 3 columns intact:
    ```html
    <table><tr><td>Methods</td><td>MOS</td><td> $Var_L$ </td></tr>
    <tr><td>GT</td><td>4.18±0.08</td><td>0.367</td></tr>
    <tr><td>GT (PWG)</td><td>3.90±0.08</td><td>/</td></tr>
    <tr><td>MAE</td><td>3.64±0.10</td><td>0.072</td></tr>
    <tr><td>FreqAR</td><td>3.80±0.09</td><td>0.175</td></tr>
    <tr><td>TimeAR</td><td>3.81±0.08</td><td>0.186</td></tr>
    <tr><td>FastSpeech 2</td><td>3.83±0.09</td><td>0.184</td></tr></table>
    ```
- **`mineru-pipeline` (8.0/10)**:
  - Clean subfigures, but suffered a **table row merging bug**: merged `GT` and `GT (PWG)` into a single garbled row:
    ```html
    <tr><td>GT GT (PWG)</td><td>4.18±0.08  $3 . 9 0 { \scriptstyle \pm 0 . 0 8 }$ </td><td>0.367 1</td></tr>
    ```
- **`paddle-vl-1.5` & `paddle-vl-1.6` (9.5/10)**:
  - Clean subfigures, beautifully formatted HTML table with LaTeX math in cells (`$4.18 \pm 0.08$`). Seamlessly joined the cross-column sentence across the bottom of col 1 and top of col 2.
- **`paddle-structure-v3` (4.0/10)**:
  - Monolithic crops (Fig 4 and Fig 5 each cropped as one whole block). Broken HTML table with collapsed rows.

---

### 3.4. Sample `fig_04` (`389G3CIB`, Page 3)
**Layout Archetype**: Massive Full-Width Neural Architecture Diagram + 2-Column Math.
* Visual Layout: Large top diagram (Fig 2) spanning both columns, containing Spiking Neural Network, Spiking DDPM, Spiking U-Net, icons, formulas, and denoising images. Caption spans both columns. Bottom text has a sentence crossing the column boundary and differential equation (1).

#### Model Comparison & Concrete Markdown Evidence
- **`mineru-vlm` & `mineru-pipeline` (9.5/10)**:
  - Both cropped Figure 2 as a single high-resolution image (`fa72be5b...jpg`).
  - **Zero Text Leakage**: None of the internal diagram text leaked into markdown body text.
  - Complete, verbatim Figure 2 caption with clean inline math.
  - LaTeX differential equation preserves equation tag `\tag{1}`:
    ```latex
    \tau \frac {\mathrm{d} V (t)}{\mathrm{d} t} = - (V (t) - V _ {\text { reset }}) + I (t),\tag{1}
    ```
- **`paddle-vl-1.5` & `paddle-vl-1.6` (9.0/10)**:
  - Clean figure crop, zero text leakage, full caption. Seamlessly merged the cross-column sentence. Clean formula, but dropped the `(1)` equation tag.
- **`paddle-structure-v3` (8.0/10)**:
  - Clean figure crop, but minor OCR noise in caption: `"threshold (c$V_{th}$"`, missing symbol $\epsilon$. Dropped equation tag.

---

### 3.5. Sample `fig_05` (`7YPR5QKN`, Page 6)
**Layout Archetype**: Asymmetric Column-Internal Multi-Figure Stacking.
* Visual Layout: Left column has Fig 3 (line plot) + Fig 4 (2x2 grid of 4 subplots `(a)`–`(d)`) + text. Right column has Fig 5 (line plot) at top + continuation text referencing Fig 5 + Section B + Section C.

#### Model Comparison & Concrete Markdown Evidence
- **`paddle-vl-1.5` & `paddle-vl-1.6` (9.5/10)**:
  - **Flawless Asymmetric Reading Order**:
    1. Fig 3 image + caption + legend symbols (`time ▪️ freq ▪️ time+freq ▪️ random ▪️ upper`).
    2. Fig 4: 4 subplots in exact `(a)` 4 kHz, `(b)` 8 kHz, `(c)` 12 kHz, `(d)` 16 kHz order + caption.
    3. Left column text down to "...From results shown in Fig. 5,".
    4. Fig 5 image + caption.
    5. Right column text: "we can observe that mix-ratio v2 outperforms the other methods on average...".
    6. Section B -> Section C.
- **`mineru-vlm` & `mineru-pipeline` (8.0/10)**:
  - Cropped Fig 3, Fig 4's 4 subplots, and Fig 5. Subplot labels in Fig 4 slightly mixed vertically vs horizontally (`(a)`, `(c)`, `(b)`, `(d)`).
  - Placed the right-column text ("we can observe that mix-ratio v2...") **before** Fig 5.
- **`paddle-structure-v3` (4.0/10)**:
  - Cropped Fig 4 as 1 coarse monolithic image. Hallucinated severe OCR garbage in Section B: `"Our evaluation was conducted in two stages, depending on   a rre e cre e  e sampling rate designated at 24 kHz... As e  ee aee  tere ee e ee e Fre-Painter..."`.

---

## 4. Synthesis & Key Findings

### 4.1. Figure Detection & Fine-Grained Subfigure Decomposition
* **MinerU (VLM & Pipeline)** excels at **fine-grained subfigure decomposition**: it detects individual subpanels (e.g. 8 subplots in `fig_02`, 4 decoder diagrams in `fig_03`, 5 spectrograms in `fig_03`), crops each cleanly, and pairs each with its sublabel `(a)`–`(h)`.
* **PaddleVL (1.5 & 1.6)** also achieves fine-grained subfigure cropping, but is highly sensitive to multi-column spatial coordinates.
* **PaddleStructure v3** almost completely lacks subfigure decomposition, opting for coarse bounding boxes that bake in subfigure labels, or dropping complex subfigure grids altogether (as in `fig_02`).

### 4.2. Caption & Cross-Column Association
* On standard cross-column spanning figures (`fig_04`), all models reliably associate captions without leaking internal diagram labels into body text.
* On **side-by-side multi-panel figures across two columns (`fig_02`)**, PaddleVL models suffer from a fundamental reading order flaw: they alternate between left and right column subplots, shoving Figure 1's caption deep into the following section text. MinerU models correctly maintain column confinement.

### 4.3. Reading Order, Math & Column-Constrained Tables
* **Math Formulas**: MinerU (VLM & Pipeline) consistently preserves equation numbering tags (`\tag{N}`), whereas all Paddle models systematically drop the equation number tags.
* **Column-Constrained Tables (`fig_03` Table 2)**: MinerU-VLM and PaddleVL (1.5/1.6) render clean, faithful HTML tables. MinerU-Pipeline suffered a row-merging defect, and PaddleStructure v3 suffered total structural collapse.
* **Sentence Continuation Across Columns**: PaddleVL models excel at recognizing and joining sentences that break across column boundaries, whereas MinerU models occasionally introduce paragraph splits or insert intervening figures.

---

## 5. Final Recommendations for Multicolumn Figure Workflows
1. **Top Recommendation: `mineru-vlm`**: Score **9.20/10**. Best-in-class for academic papers featuring multi-panel subfigures, complex system architectures, and mathematical equations. It avoids catastrophic column-crossing bugs and maintains the highest markdown fidelity.
2. **Alternative for Non-Grid Asymmetric Layouts: `paddle-vl-1.6` / `1.5`**: Score **8.20/10**. Highly capable when figures are clearly separated into distinct columns, offering superior cross-column sentence joining. However, avoid using PaddleVL on papers with parallel side-by-side subfigure grids (`fig_02` archetype).
3. **Deprecate for Multicolumn Figures: `paddle-structure-v3`**: Score **4.80/10**. Unsuitable for complex two-column academic layouts due to high risk of dropping subfigures, collapsing tables, and generating hallucinated OCR noise.
