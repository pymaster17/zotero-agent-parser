# Benchmark Evaluation Report: Dense Formulas & Mathematical Derivations (`dense_formulas`)

**Category:** `dense_formulas` (密集数学公式与定理推导：多行对齐公式、矩阵、定理/证明推导、复杂上下标与行内特殊符号)  
**Evaluator:** Visual & Structural Benchmark Agent  
**Date:** 2026-11-11  
**Samples Evaluated:** `formula_01`, `formula_02`, `formula_03`, `formula_04`, `formula_05`  
**Models Evaluated:**
1. `mineru-vlm` (Official, with `is_ocr: true`)
2. `mineru-pipeline` (Official, with `is_ocr: true`)
3. `paddle-vl-1.6`
4. `paddle-vl-1.5`
5. `paddle-structure-v3`

---

## 1. Executive Summary & Model Rankings

In scientific document parsing, mathematical formulations represent one of the highest barriers to entry. Beyond basic OCR text transcription, a capable parser must preserve:
1. **Display Formula Layout & Numbering**: Accurate LaTeX environments (`align`, `cases`, `array`), fraction nesting, and critical equation numbering (`\tag{1}`..`\tag{16}`).
2. **Inline Math & Symbolic Fidelity**: Exact preservation of subscripts/superscripts (e.g. $\lambda_{KL}^{z_2}$, $s^\pm(t)$), specialized operators ($\odot$, $\parallel$, $\stackrel{\mathrm{def}}{=}$, $\top$), bold vector/matrix typographies, and zero hallucinated LaTeX accents.
3. **Reading Order Across Column Boundaries**: Coherent logical progression of proofs, definitions, lemmas, and multi-line derivations across single-column appendices and two-column layouts.

### Overall Score Matrix (0–10 Scale)

| Rank | Model | Display Formula Acc (40%) | Inline Math Fidelity (35%) | Reading Order / Structure (25%) | Overall Score | Tier |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **`mineru-vlm`** | **9.50** | **9.64** | **9.78** | **9.64** | **S-Tier (Top Performer)** |
| **2** | **`mineru-pipeline`** | **9.08** | **9.04** | **9.78** | **9.30** | **A-Tier** |
| **3** | **`paddle-vl-1.6`** | **6.18** | **8.32** | **8.16** | **7.55** | **B-Tier** |
| **4** | **`paddle-vl-1.5`** | **6.06** | **7.92** | **8.16** | **7.38** | **B-Tier** |
| **5** | **`paddle-structure-v3`** | **4.24** | **4.96** | **7.20** | **5.47** | **C-Tier** |

### Per-Sample Overall Scores

| Sample ID | Key | Page | mineru-vlm | mineru-pipeline | paddle-vl-1.6 | paddle-vl-1.5 | paddle-structure-v3 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`formula_01`** | `8CFPV7EW` | 16 | **9.70** | 9.43 | 7.70 | 7.43 | 5.17 |
| **`formula_02`** | `4KSUUFMX` | 3 | **9.73** | 9.23 | 6.73 | 6.67 | 6.43 |
| **`formula_03`** | `7IDEJIWA` | 3 | **9.43** | 9.03 | 7.80 | 7.60 | 5.43 |
| **`formula_04`** | `3FFZC4N5` | 5 | **9.67** | 9.23 | 7.73 | 7.67 | 4.83 |
| **`formula_05`** | `295EYKWV` | 4 | **9.67** | 9.57 | 7.80 | 7.53 | 5.47 |
| **Average** | — | — | **9.64** | **9.30** | **7.55** | **7.38** | **5.47** |

---

## 2. Key Qualitative Findings Across Models

### 1. `mineru-vlm` (Rank 1 — 9.64 / 10, S-Tier)
- **Strengths:** 
  - **Highest Math Fidelity:** Incorporating visual OCR (`is_ocr: true`) resolved digital font-encoding issues (such as broken unicode replacement glyphs `` in `formula_05`), producing pristine inline formulas `$q(z_2 \mid s)$`, `$s \in \mathcal{S}(a^{\mathrm{ref}})$`, and restored inline Greek tokens like $\epsilon$ in `formula_02`.
  - **Unmatched Equation Tag Retention:** Systematically recognized and appended LaTeX equation numbers (`\tag{4}`..`\tag{13}` in sample 1, `\tag{1}`..`\tag{7}` in sample 2, `\tag{10}`..`\tag{14}` in sample 4, and all 12 tags `\tag{5}`..`\tag{16}` in sample 5).
  - **Flawless Multi-Column Reading Order:** Handled dense two-column text-to-formula transitions with zero column intermingling.
- **Minor Trade-offs:**
  - Slight equation tag offset on sample 3 where equation (1) had no tag and equation (2) took `\tag{1}`, followed by plain text `(2)`.
  - Very rare OCR character confusion ($L_{KL}^{22}$ vs $L_{KL}^{z_2}$ in one sentence of `formula_05`).

### 2. `mineru-pipeline` (Rank 2 — 9.30 / 10, A-Tier)
- **Strengths:** 
  - Reconstructed nearly all display equations with valid LaTeX syntax and preserved most equation numbering.
  - With `is_ocr: true`, successfully eliminated font-encoding replacement characters `` in `formula_05`, outputting clean text `$q(z_2 \mid s)$` and `$s \in S(a^{\mathrm{ref}})$`.
  - Robust structural paragraph segmentation and column flow identical to VLM.
- **Weaknesses:**
  - Occasionally dropped isolated equation tags (e.g. omitted `\tag{7}` in `formula_02`).
  - Small hallucinated characters inside piecewise branches (e.g. `\ : .` in sample 4 Eq. 11/12) and symbol substitution (euro symbol `€` instead of $\epsilon$ in `formula_02`).

### 3. `paddle-vl-1.6` (Rank 3 — 7.55 / 10, B-Tier)
- **Strengths:** 
  - Clean and valid LaTeX equation syntax for standard formulas.
  - Cleanly rendered multi-case functions using standard `\begin{cases} ... \end{cases}`.
- **Critical Weaknesses:**
  - **Complete Equation Number Loss:** Stripped out every single equation number tag (`(1)`..`(16)`) across all 5 test samples. All equations become unreferenced anonymous blocks.
  - **Reading Order Defect in `formula_02`:** Completely inverted Section 3, placing introductory paragraph text before the section header, placing Equation (1) before the description of the Diffusion Process, and breaking Equation (3)'s multi-line inequality in half with prose inserted into the middle.

### 4. `paddle-vl-1.5` (Rank 4 — 7.38 / 10, B-Tier)
- **Critical Weaknesses:**
  - Completely omitted all equation numbers across all samples.
  - Identical reading order inversion and split-equation defect in `formula_02`.
  - Dropped exponents or indices (e.g. `\lambda_{KL}^2` instead of `\lambda_{KL}^{z_2}`).

### 5. `paddle-structure-v3` (Rank 5 — 5.47 / 10, C-Tier)
- **Critical Failures:**
  - **Heavily Corrupted LaTeX Syntax:** Repeatedly produced absurdly deep nested arrays:
    ```latex
    \begin{aligned}{\mathsf{\small{\begin{array}{c}{\mathsf{\small{\begin{array}{c}{\mathsf{\small{\ell}}C o r r e c t l o g i t i n c r e a s e s}}\\ \end{array}}}\\ \end{array}}}}
    ```
  - **Hallucinated Accents & Glyphs:** Generated non-existent math symbols like `\stackrel{\mathrm{~\tiny~\hat{~}~}}{=}`, `\mathbf{\alpha}^l\mathbf{\hat{(}}t\mathbf{)}`, `g_{\sigma_{z_1}}\bar{(\cdot, \cdot)}`, `d = \frac{\vec{D}}{H}` (hallucinated vector arrow), and `\dot{\boldsymbol{\imath}}s`.
  - **Equation Tag Loss & Leakage:** Omitted tags, while occasionally leaking orphan fragments like trailing `\quad (7)` or `.. (12)`.

---

## 3. Detailed Per-Sample Evaluation Breakdown

---

### Sample 1: `formula_01` (Key: `8CFPV7EW`, Page 16)
**Paper:** *In-Place Test-Time Training* (Feng et al., 2026)  
**Layout:** Single-column Appendix formal mathematical proof  
**Key Challenges:** Restatement of Theorem 1 with condition-labeled inequality bounds (Eqs. 4–6), followed by an 8-step analytical proof (Eqs. 7–13) featuring vector-matrix transpose products ($e_w^\top (\Delta \mathbf{W}_{down})\mathbf{z}_n$), summation over prior sets, expectation linearity, and Case 1 asymptotic lower bounds.

| Metric | mineru-vlm | mineru-pipeline | paddle-vl-1.6 | paddle-vl-1.5 | paddle-structure-v3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Display Formula Acc** | 9.7 | 9.3 | 6.0 | 5.8 | 3.5 |
| **Inline Math Fidelity** | 9.6 | 9.2 | 8.6 | 8.0 | 4.5 |
| **Reading Order / Structure** | 9.8 | 9.8 | 8.5 | 8.5 | 7.5 |
| **Overall Score** | **9.70** | **9.43** | **7.70** | **7.43** | **5.17** |

#### Evidence & LaTeX Quotes
- **Condition-Labeled Bounds (Eqs. 4–5):**
  - `mineru-vlm` perfectly typeset the label and formula together with the tag:
    ```latex
    \text {(Correct logit increases)} \quad \mathbb {E} \left[ \Delta \ell_ {n} [ v ^ {*} ] \right] \geq \lambda_ {l r} \cdot c _ {n o r m} ^ {2} \cdot c _ {a l i g n},\tag{4}
    ```
  - `mineru-pipeline` wrapped the labeled bounds in `\begin{array}` while preserving the tag:
    ```latex
    \begin{array} { r l } { ( \mathsf { C o r r e c t \mathsf { l o g i t i n c r e a s e s } } ) } & { { } \mathbb { E } \left[ \Delta \ell _ { n } \big [ v ^ { * } \big ] \right] \ge \lambda _ { l r } \cdot c _ { n o r m } ^ { 2 } \cdot c _ { a l i g n } , } \end{array}\tag{4}
    ```
  - `paddle-vl-1.6` stripped the equation number completely:
    ```markdown
    (Correct logit increases)
    $$ \mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]\geq\lambda_{l r}\cdot c_{n o r m}^{2}\cdot c_{a l i g n}, $$
    ```
  - `paddle-structure-v3` produced severe nested array corruption:
    ```latex
    \begin{aligned}{\mathsf{\small{\begin{array}{c}{\mathsf{\small{\begin{array}{c}{\mathsf{\small{\ell}}C o r r e c t l o g i t i n c r e a s e s}}\\ \end{array}}}\\ \end{array}}}}&{{}\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]\geq\dots}
    ```

---

### Sample 2: `formula_02` (Key: `4KSUUFMX`, Page 3)
**Paper:** *RMSSinger: Realistic-Music-Score based Singing Voice Synthesis* (He et al., 2023)  
**Layout:** Two-column dense mathematical derivations, zero figures  
**Key Challenges:** Wall-to-wall equations across both columns: product series ($\prod_{t=1}^T$), multi-line variational lower bounds with nested expectations and KL divergences ($\mathcal{D}_{KL}$), Gaussian diffusion parameterization with square root fractions, and discrete multinomial categorical posterior formulas featuring Hadamard elementwise products ($\odot$), summations, and nested fractions (Eqs. 1–7).

| Metric | mineru-vlm | mineru-pipeline | paddle-vl-1.6 | paddle-vl-1.5 | paddle-structure-v3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Display Formula Acc** | 9.6 | 8.8 | 6.0 | 6.0 | 5.0 |
| **Inline Math Fidelity** | 9.8 | 9.1 | 8.2 | 8.0 | 6.5 |
| **Reading Order / Structure** | 9.8 | 9.8 | 6.0 | 6.0 | 7.8 |
| **Overall Score** | **9.73** | **9.23** | **6.73** | **6.67** | **6.43** |

#### Evidence & LaTeX Quotes
- **Reading Order Inversion:**
  - `paddle-vl-1.5` and `paddle-vl-1.6` placed introductory prose before `## 3 Diffusion Models`:
    ```markdown
    Diffusion models(Sohl-Dickstein et al., 2015; Ho et al., 2020...) are a paradigm...
    ## 3 Diffusion Models
    $$ q(x_{1:T}|x_0) = \prod_{t=1}^T q(x_t|x_{t-1}) $$
    Diffusion Process The diffusion process gradually perturbs...
    ```
- **Splitting Multi-Line Inequality:**
  - In `paddle-vl-1.6`, Equation (3) was split into two separate formula blocks with paragraph text inserted between them:
    ```markdown
    $$ E[-l o g p_{\theta}(x_{0})]\leq $$
    where $p_\theta(x_{t-1}|x_t)$ are parameterized...
    $$ \begin{aligned}&E_q[-log p(x_T) - \sum_{t\ge 1} ... ] = \mathcal{L} ... \end{aligned} $$
    ```
- **Hadamard Product in Posterior (Eq. 7):**
  - Both `mineru-vlm` and `mineru-pipeline` accurately captured the elementwise product operator:
    ```latex
    \tilde {\theta} = [ \alpha_ {t} x _ {t} + (1 - \alpha_ {t}) / K ] \odot [ \bar {\alpha} _ {t - 1} x _ {0} + (1 - \bar {\alpha} _ {t - 1}) / K ]
    ```
  - `mineru-vlm` preserved `\tag {7}`, while `mineru-pipeline` omitted the tag on Eq. (7).

---

### Sample 3: `formula_03` (Key: `7IDEJIWA`, Page 3)
**Paper:** *DiaPer: End-to-End Neural Diarization with Perceiver-Based Attractors* (Landini et al., 2024)  
**Layout:** Two-column transformer & attention matrix algebra  
**Key Challenges:** 11 numbered equations (Eqs. 4–11 tightly stacked in right column). Features Multi-Head Self-Attention ($MHSA$), Layer Normalization ($LN$), position-wise Feed-Forward ($FF$), scaled dot-product attention Softmax with transpose inner products and square root denominator ($\frac{\bar{\mathbf{E}} \mathbf{Q} (\bar{\mathbf{E}} \mathbf{K})^\top}{\sqrt{d}}$), vector concatenation matrix $[C_1 \dots C_H]\mathbf{O}$, conditioning transformations.

| Metric | mineru-vlm | mineru-pipeline | paddle-vl-1.6 | paddle-vl-1.5 | paddle-structure-v3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Display Formula Acc** | 9.0 | 8.8 | 6.2 | 6.0 | 4.5 |
| **Inline Math Fidelity** | 9.5 | 8.5 | 8.2 | 7.8 | 4.8 |
| **Reading Order / Structure** | 9.8 | 9.8 | 9.0 | 9.0 | 7.0 |
| **Overall Score** | **9.43** | **9.03** | **7.80** | **7.60** | **5.43** |

#### Evidence & LaTeX Quotes
- **Attention Softmax Equation (Eq. 7):**
  - `mineru-vlm`:
    ```latex
    \mathbf {C} _ {h} ^ {(l)} = \text { Softmax } \left(\frac {\bar {\mathbf {E}} ^ {(l - 1)} \mathbf {Q} _ {h} ^ {(l)} (\bar {\mathbf {E}} ^ {(l - 1)} \mathbf {K} _ {h} ^ {(l)}) ^ {\top}}{\sqrt {d}}\right) (\bar {\mathbf {E}} ^ {(l - 1)} \mathbf {V} _ {h} ^ {(l)})\tag{7}
    ```
- **Hallucinations in Pipeline & Structure-v3:**
  - `mineru-pipeline` hallucinated `\cdot \mathbf{\mu}` inside Equation (8):
    ```latex
    MHSA^{(l)}(\bar{\mathbf{E}}^{(l-1)}) = [\mathbf{C}_1^{(l)} \cdot \mathbf{\mu} ... \mathbf{C}_H^{(l)}] \mathbf{O}^{(l)}
    ```
  - `paddle-structure-v3` hallucinated a vector arrow on the dimension scalar: `d = \frac{\vec{D}}{H}`, an overline accent on `\overline{\mathbf{b}_2}`, and a tilde over the exponent in $\mathbb{R}^{A \times D\widetilde{1}}$.

---

### Sample 4: `formula_04` (Key: `3FFZC4N5`, Page 5)
**Paper:** *SpikeLM: Towards General Spike-Driven Language Modeling...* (Xing et al., 2024)  
**Layout:** Two-column piecewise functions, image chart at top-left, mathematical lemmas  
**Key Challenges:** Dual 3-branch piecewise case functions with large curly braces and interval conditions ($s^\pm(t) = \begin{cases}\dots\end{cases}$ in Eqs. 11 and 12), formal Lemma 1 statement with improper expectation integral proof ($\int_{-\infty}^\infty |m| f(m) dm$), definition equality operator $\stackrel{\mathrm{def}}{=}$ (Eq. 10), multi-level sign/parenthesis sub/superscripts ($s^\pm(t)$, $m_i^{l,(1)}(t)$), and function composition chains ($f^L \circ \dots \circ f^1$).

| Metric | mineru-vlm | mineru-pipeline | paddle-vl-1.6 | paddle-vl-1.5 | paddle-structure-v3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Display Formula Acc** | 9.6 | 9.2 | 6.5 | 6.5 | 4.0 |
| **Inline Math Fidelity** | 9.7 | 8.8 | 8.2 | 8.0 | 4.0 |
| **Reading Order / Structure** | 9.7 | 9.7 | 8.5 | 8.5 | 6.5 |
| **Overall Score** | **9.67** | **9.23** | **7.73** | **7.67** | **4.83** |

#### Evidence & LaTeX Quotes
- **Piecewise Case Equations (Eqs. 11 & 12):**
  - `mineru-vlm`:
    ```latex
    \boldsymbol {s} ^ {\pm} (t) = \left\{ \begin{array}{l l} - 1, & \text {if} \boldsymbol {m} (t) < - \boldsymbol {\alpha} (t) \\ 0, & \text {if} \boldsymbol {m} (t) \in (- \boldsymbol {\alpha} (t), + \boldsymbol {\alpha} (t)) \\ + 1, & \text {if} \boldsymbol {m} (t) > + \boldsymbol {\alpha} (t) \end{array} \right..\tag{11}
    ```
  - `mineru-pipeline` added unnecessary trailing punctuation `\ : .` inside the conditions:
    ```latex
    s ^ { \pm } ( t ) = \left\{ \begin{array} { l l } ... { 0 , } & { \mathrm { i f } m ( t ) \in ( - \alpha ( t ) , + \alpha ( t ) ) \ : . } \end{array} \right.\tag{11}
    ```
  - `paddle-structure-v3` hallucinated an absurd accent structure over the equals sign:
    ```latex
    \mathbf{\alpha}^{l}(t)\stackrel{\mathrm{~\tiny~\hat{~}~}}{=}k\mathbb{E}[|\mathbf{m}^{\dot{l}}(t)|]
    ```

---

### Sample 5: `formula_05` (Key: `295EYKWV`, Page 4)
**Paper:** *CapTalk: Unified Voice Design for Dialogue Speech Generation* (Su et al., 2026)  
**Layout:** Full-page two-column hierarchical variational Bayes, 12 numbered equations, zero figures  
**Key Challenges:** Multi-term objective balancing with double sub/superscripts ($\lambda_{KL}^{z_2} L_{KL}^{z_2}$), factorized hierarchical posteriors, diagonal Gaussian distributions with vector means, empirical mini-batch KL divergence sums with double vertical bars ($\parallel$), stop-gradient operators ($sg(\cdot)$), and Euclidean norm loss formulations.

| Metric | mineru-vlm | mineru-pipeline | paddle-vl-1.6 | paddle-vl-1.5 | paddle-structure-v3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Display Formula Acc** | 9.6 | 9.3 | 6.2 | 6.0 | 4.2 |
| **Inline Math Fidelity** | 9.6 | 9.6 | 8.4 | 7.8 | 5.0 |
| **Reading Order / Structure** | 9.8 | 9.8 | 8.8 | 8.8 | 7.2 |
| **Overall Score** | **9.67** | **9.57** | **7.80** | **7.53** | **5.47** |

#### Evidence & LaTeX Quotes
- **12 Equation Numbers Captured:**
  - Both `mineru-vlm` and `mineru-pipeline` achieved 100% tag capture rate on all 12 equations from `\tag{5}` to `\tag{16}`.
  - `paddle-vl-1.5`, `paddle-vl-1.6`, and `paddle-structure-v3` failed on 100% of the tags, capturing 0 tags.
- **Font-Encoding Defect Resolution with `is_ocr: true`:**
  - In previous runs without OCR, `mineru-vlm` and `mineru-pipeline` suffered from broken unicode replacement characters: `regularize the segment posterior (2 | ) toward...`.
  - With `is_ocr: true`, both models successfully resolved this to clean text: `q(z2 | s)` / `$q(z_2 \mid s)$`.

---

## 4. Final Recommendations

1. **Top Production Recommendation: `mineru-vlm` (Official, `is_ocr: true` — 9.64 / 10)**
   - The undisputed champion for STEM, machine learning, physics, and mathematical papers. Provides pristine display formula layout, comprehensive equation numbering, and robust protection against font-encoding corruption in digital PDFs.
2. **High-Throughput Batch Processing: `mineru-pipeline` (Official, `is_ocr: true` — 9.30 / 10)**
   - Strong runner-up closely trailing the VLM model. Excellent for pipeline architectures where VLM latency or GPU memory constraints apply.
3. **PaddleOCR Shortcomings for Formulas:**
   - Paddle-VL models must implement equation tag detection (`\tag{N}`) and fix column top-boundary reading order heuristics before being viable in math-heavy research literature.
