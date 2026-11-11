# Category 1: Complex Tables — Comprehensive Visual & Structural Evaluation Report

## 1. Executive Summary & Model Rankings

In this evaluation, five official document parsing models (**MinerU-VLM**, **Paddle-VL-1.5**, **Paddle-VL-1.6**, **MinerU-Pipeline**, and **Paddle-Structure-V3**) were evaluated across 5 challenging academic test pages containing complex tabular structures:
- Multi-level hierarchical headers (`colspan` / `rowspan`)
- Full-width two-column spanning tables
- Stacked sub-tables with colored background shading and internal dashed rules
- Wide multi-column tables (up to 21 columns)
- Unicode symbols (✓, ✗, ①, ②, ③, ~), inline LaTeX math headers, and dense ± standard deviation intervals

All MinerU models evaluated here reflect the official production configuration (`is_ocr: true`).

### Overall Rankings & Benchmark Score Summary

| Rank | Model | Overall Score | Header Hierarchy (0-10) | Cell & Symbol Fidelity (0-10) | Caption & Context Integrity (0-10) | Evaluation Summary |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **MinerU-VLM** (`is_ocr: true`) | **9.62** | **9.80** | **9.40** | **9.66** | **Champion for Complex Tables**. Unrivaled table structural extraction; flawlessly preserves 3-row hierarchies, `rowspan` groupings, and full 11/21-column widths. Surrounding text quality is pristine with clean inline math and restored line-break hyphens. Only minor flaw is converting circled numbers ①②③ to plain digits 1 2 3. |
| **2** | **Paddle-VL-1.5** | **9.22** | **9.20** | **9.10** | **9.40** | **High Symbol Fidelity**. Strong visual OCR and exact preservation of circled numbers (①, ②, ③) and Unicode marks (✓, ✗). Weakness: truncates/drops the rightmost column (`AVG.`) when sub-tables contain dual row headers (`table_03`). |
| **3** | **Paddle-VL-1.6** | **9.02** | **8.80** | **8.90** | **9.40** | **Strong performance**, but exhibits slight regressions compared to v1.5: misattributes `rowspan` in ablation tables and occasionally drops superscript asterisks (`*`) in LaTeX math headers. |
| **4** | **MinerU-Pipeline** (`is_ocr: true`) | **6.30** | **6.10** | **5.60** | **7.80** | **Heuristic table parsing bottleneck**. While OCR helps plain body text, traditional bounding-box table recognition fails on complex spanning structures: merges numbers vertically across rows (e.g. `1.73 0.849`), drops `colspan`, scrambles 2-level headers, and spaces LaTeX math. |
| **5** | **Paddle-Structure-V3** | **2.48** | **1.60** | **1.80** | **4.80** | **Catastrophic collapse**. Traditional layout analysis completely fails on two-column academic pages: merges entire columns/rows into single text blobs, hallucinates header cells, and omits captions and data rows. |

---

## 2. Test Dataset Overview

| Sample ID | Paper Key | Page | Source Paper | Key Structural Layout Challenges |
| :--- | :--- | :---: | :--- | :--- |
| **`table_01`** | `5ZAHCFHC` | 4 | Lim et al. (2026), *Speaking Longer Than Learned: Training-Free Long-Form Generation for Full-Stream Text-to-Speech* | • **Table 1**: Spanning 2-column table with 3-row hierarchical header (Objective Metrics → Overall & 7 segment ranges; Subjective → MOS ↑); 2-row merged cells (`rowspan=2`) for 6 models; ± intervals.<br>• **Table 2**: Ablation table with shaded section headers (`colspan=4`), multi-row groupings (`rowspan=3/4/5`), and inline math equations ($W=625, b=0.5, \psi_{\text{target}}=0.1$). |
| **`table_02`** | `6DJBF3K8` | 23 | Shi et al., *SAM Audio: Segment Anything in Audio* | • **Table 10**: Massive 21-column wide spanning table across full page width.<br>• 2-level header: 6 audio categories (`General SFX`, `Speech`, `Speaker`, `Music`, `Instr(wild)`, `Instr(pro)`), each with 3 sub-columns `SAJ \| CLAP \| OVR`.<br>• Unicode symbols (✓, ✗), dashes `-`, citations in row labels, and bold summary row. |
| **`table_03`** | `5U2636KD` | 7 | Pang et al. (2024), *Anchor-based Large Language Models* | • **Table 1**: Stacked sub-tables (a) Zero-Shot and (b) Five-Shot across 9 benchmarks (11 total columns: Model, Metric, 9 benchmarks including `AVG.`).<br>• Colored cell background fills (green shades for $\mathcal{C}_\Downarrow$, gradient blue shades for $\mathcal{T}_\Uparrow$).<br>• Dashed internal gridlines, math sub-indices ($L_d, L_x, L_{kv}, \mathcal{C}_\Downarrow, \mathcal{T}_\Uparrow$). |
| **`table_04`** | `5FUIUHVS` | 4 | Yang et al. (2022), *Speech Representation Disentanglement with Adversarial Mutual Information Learning...* | • **Table 1**: Full-width 10-column spanning table at top of two-column layout.<br>• LaTeX math loss formulations in headers ($Our\ Model^*$, $w/o\ \mathcal{L}_{p\text{-recon}}^*$, $w/o\ \mathcal{L}_{MI}^*$, $w/o\ \mathcal{L}_{CLS}^*$).<br>• Vertical column divider line separating baseline vs. ablation sections.<br>• Dense numeric entries with ± standard errors and bold best scores. |
| **`table_05`** | `7JJSGP8A` | 3 | Sun et al. (2025), *LLaSO: A Foundational Framework for Large Multimodal Models in Speech and Audio Processing* | • **Table 1**: 8 heterogeneous attribute columns spanning top of page.<br>• Colored Unicode checkmarks (✓) and crosses (✗).<br>• Circled footnote numerals (①, ②, ③) indicating modality support inside data cells.<br>• Approximate value tildes (`~57.3K`, `~1.2M`, `~25.5M`, `~4.4K`, `~89.5K`). |

---

## 3. Detailed Per-Sample Evaluation Matrix

### Sample `table_01` (Hierarchical 3-Level Header, Spanning 2 Columns, Multi-Row `rowspan`)
| Model | Header Hierarchy | Cell & Symbol Fidelity | Caption & Context | Overall | Key Observations & Defects |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MinerU-VLM** | **10.0** | **10.0** | **9.8** | **9.9** | **Flawless**. Perfectly preserved 3-tier header in Table 1 (`rowspan=3`, `colspan=8`, `colspan=7`). Table 2 ablation accurately preserved `colspan=4` for shaded headers and `rowspan=3` for Window. Pristine text accuracy with term correction (`VoXstream2`). |
| **Paddle-VL-1.5** | **9.5** | **9.5** | **9.5** | **9.5** | **Excellent**. Accurate 3-level header hierarchy, LaTeX math arrows `$\downarrow$`, `$\uparrow$`, and `$\pm$`. |
| **Paddle-VL-1.6** | **8.5** | **9.0** | **9.5** | **9.0** | **Rowspan regression in Table 2**. Erroneously assigned `Default` `rowspan=2`, incorrectly subordinating `W=500` under Default instead of Window. |
| **MinerU-Pipeline** | **4.0** | **3.0** | **8.0** | **4.5** | **Catastrophic cell merging**. Completely lost `colspan=7` in header. In data rows, concatenated WER and SPK-SIM values across rows into single cells (`<td>1.73 0.849</td>`). |
| **Paddle-Structure-V3** | **2.0** | **3.0** | **7.0** | **3.5** | **Severe hallucination & collapse**. Hallucinated Table 1 header as `<td colspan="8">0.615 0.58</td>`! Table 2 collapsed headers and cells into `<td colspan="4">Window size (No bias) 8.63 $W=625$...</td>`. |

### Sample `table_02` (Massive 21-Column Table, Unicode Marks, Missing-Value Dashes)
| Model | Header Hierarchy | Cell & Symbol Fidelity | Caption & Context | Overall | Key Observations & Defects |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MinerU-VLM** | **10.0** | **9.5** | **9.5** | **9.7** | **Flawless 21 columns**. `rowspan=2` for first 3 columns, `colspan=3` across all 6 audio domains. Preserved checkmarks `✓`, crosses `✘`, dashes `-`, and bold summary row `SAM AUDIO`. |
| **Paddle-VL-1.5** | **10.0** | **9.5** | **9.5** | **9.7** | **Flawless 21 columns**. Perfect header hierarchy. Preserved exact `✓` and `✗` glyphs, dashes, citations, and summary row. |
| **Paddle-VL-1.6** | **10.0** | **9.5** | **9.5** | **9.7** | **Flawless 21 columns**. Equivalent to v1.5 with exact 21 columns and symbol fidelity. |
| **MinerU-Pipeline** | **4.0** | **4.0** | **6.0** | **4.5** | **Header & cell scrambled**. Scrambled headers (`<td colspan="4">General SFX</td><td colspan="2">Speech</td>...`). Concatenated columns into `<td>3.59 4.67</td>`. Dropped Figure 7 caption. |
| **Paddle-Structure-V3** | **2.0** | **2.0** | **4.0** | **2.5** | **Row truncation & missing captions**. Scrambled headers; completely dropped the `SAM AUDIO` bottom row; omitted Table 10 and Figure 7 captions. |

### Sample `table_03` (Dual Sub-Tables, Colored Cells, Math Sub-Metrics, 11 Columns)
| Model | Header Hierarchy | Cell & Symbol Fidelity | Caption & Context | Overall | Key Observations & Defects |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MinerU-VLM** | **9.5** | **9.5** | **9.6** | **9.5** | **Only model family preserving all 11 columns**. Cleanly decoupled sub-tables (a) and (b). Used `<td colspan="2">` to account for dual row headers and preserved the rightmost `AVG.` column throughout. Clean math notation in caption. |
| **Paddle-VL-1.5** | **7.5** | **7.0** | **9.0** | **7.8** | **Dropped AVG column on model rows**. Defined header with only 10 columns instead of 11, causing the `AVG.` score (e.g. `69.1`) to be dropped from rows containing Model and Metric names. |
| **Paddle-VL-1.6** | **7.0** | **6.5** | **9.0** | **7.5** | **Dropped AVG column on metric rows**. Dropped `AVG.` values (e.g. `334` in $L_d$ row, `69` in $L_x$ row) due to 10-column header truncation. |
| **MinerU-Pipeline** | **6.0** | **6.5** | **7.5** | **6.7** | Preserved the `AVG.` column, but internal alignment was shifted and math formatting was overly spaced (`$L _ { d }$`, `$\tau _ { \Uparrow }$`). Merged `Llama2-7B` and `+AnSAN` row labels. |
| **Paddle-Structure-V3** | **2.0** | **2.0** | **5.0** | **2.8** | **Layout collapse**. Scrambled cells together (`<td>一 一 $L_d$ $L_x$</td><td>OBQA 89 18</td><td>(a) The Z...</td>`). |

### Sample `table_04` (Full-Width Spanning Table, LaTeX Math Headers, Dense ± Intervals)
| Model | Header Hierarchy | Cell & Symbol Fidelity | Caption & Context | Overall | Key Observations & Defects |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MinerU-VLM** | **9.5** | **9.5** | **10.0** | **9.7** | **Flawless math & numbers**. Preserved all LaTeX math loss headers with asterisks (`w/o $\mathcal{L}_{\text{p-recon}}$ *`, `w/o $\mathcal{L}_{\text{MI}}$ *`, `w/o $\mathcal{L}_{\text{CLS}}$ *`). Numbers and ± intervals 100% exact. Cleaned Fig 5 caption without math hallucination. |
| **Paddle-VL-1.5** | **9.0** | **9.5** | **9.5** | **9.3** | **Typo in header**. Preserved math headers and asterisks, but misread column 6 as `VQMVC` (omitted letter `I` from `VQMIVC`). |
| **Paddle-VL-1.6** | **8.5** | **9.5** | **9.5** | **9.1** | **Dropped asterisks in headers**. Dropped superscript asterisks in columns 8, 9, 10 (`w/o $\mathcal{L}_{p-recon}$` instead of `w/o $\mathcal{L}_{p-recon}*$`). |
| **MinerU-Pipeline** | **8.0** | **8.5** | **8.5** | **8.3** | Overly spaced LaTeX equations (`$\mathrm { w } / \mathrm { o } ~ \mathcal { L } _ { \mathrm { p - r e c o n } } . *$` with errant dot). Fig 5 caption contains math hallucination string. |
| **Paddle-Structure-V3** | **1.0** | **1.0** | **4.0** | **1.8** | **Complete structural collapse**. Crammed all 7 row headers into cell (0,0), all AutoVC numbers into cell (0,1), leaving all other rows empty. |

### Sample `table_05` (Circled Numerals ①②③, Colored Check/Cross Marks, Tildes ~)
| Model | Header Hierarchy | Cell & Symbol Fidelity | Caption & Context | Overall | Key Observations & Defects |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Paddle-VL-1.5** | **10.0** | **10.0** | **9.5** | **9.8** | **Perfection**. Preserved exact circled numbers (`①`, `②`, `③`), Unicode `✓` and `✗`, tildes `~57.3K`, and dashes `-`. |
| **Paddle-VL-1.6** | **10.0** | **10.0** | **9.5** | **9.8** | **Perfection**. Identical flawless output preserving circled glyphs, check/cross marks, and tildes. |
| **MinerU-VLM** | **10.0** | **8.5** | **9.4** | **9.3** | **Circled glyph degradation**. Simplified circled numbers `①`, `②`, `③` into plain digits `1`, `2`, `3`. Replaced `✓` with `√` and `✗` with `✕`. Values otherwise exact. Restored line-break hyphens. |
| **MinerU-Pipeline** | **8.5** | **6.0** | **9.0** | **7.5** | Replaced dashes `-` with empty cells. Omitted checkmarks in rows 6 & 7 (SALMONN & LLaSO Corpus). Replaced cross with ASCII `X`. |
| **Paddle-Structure-V3** | **1.0** | **1.0** | **4.0** | **1.8** | **Complete layout collapse**. Crammed all dataset names into cell (0,0) (`Name AVQA COTA Oe OpenASQA SIFT-50M`). |

---

## 4. Key Error Quotations & Direct Code Comparisons

### Error Case 1: Multi-Row Concatenation Bug in MinerU-Pipeline (`table_01`)
In `table_01`, Table 1 features two metric sub-rows per model (`WER ↓` and `SPK-SIM ↑`).
- **Ground Truth**:
  - `WER ↓`: `1.86`, `1.73`, `1.62`, `1.93`, `1.99`, `1.78`, `1.66`, `2.18`
  - `SPK-SIM ↑`: `0.832`, `0.849`, `0.837`, `0.834`, `0.834`, `0.831`, `0.832`, `0.826`
- **MinerU-Pipeline Output**:
  ```html
  <tr><td>Ground Truth (GT)</td><td></td><td></td><td>0-30</td><td>30-60</td><td>60-90</td><td>90-120</td><td>120-150</td><td>150-180</td><td>180-210</td><td rowspan="2"></td></tr>
  <tr><td>WER↓</td><td>1.86</td><td>1.73 0.849</td><td>1.62 0.837</td><td>1.93</td><td>1.99</td><td>1.78</td><td>1.66</td><td>2.18 0.826</td></tr>
  ```
  *Analysis*: MinerU-Pipeline failed to recognize that `SPK-SIM` is a separate row and vertically concatenated numbers across rows into `1.73 0.849`, completely corrupting the data!

### Error Case 2: Column Dropping Bug in Paddle-VL-1.5/1.6 (`table_03`)
In `table_03`, Table 1 Five-Shot performance has 11 columns (Model, Metric, 8 task benchmarks, and `AVG.`).
- **Ground Truth**: `Llama2-7B | Acc | 37.2 | 73.7 | 79.8 | 50.0 | 78.7 | 58.3 | 96.8 | 78.4 | 69.1`
- **Paddle-VL-1.5 Output**:
  ```html
  <tr><td>Llama2-7B</td><td>Acc</td><td>37.2</td><td>73.7</td><td>79.8</td><td>50.0</td><td>78.7</td><td>58.3</td><td>96.8</td><td>78.4</td></tr>
  ```
  *Analysis*: The model created only 10 `<td>` elements in the row, dropping `69.1` (the `AVG.` column) because it assumed the table only had 10 columns!
- **MinerU-VLM Output (Correct)**:
  ```html
  <tr><td colspan="2"></td><td>OBQA</td><td>WG</td><td>ARC-e</td><td>ARC-c</td><td>PIQA</td><td>HS</td><td>SCIQ</td><td>BoolQ</td><td>AVG.</td></tr>
  <tr><td>Llama2-7B</td><td>Acc</td><td>37.2</td><td>73.7</td><td>79.8</td><td>50.0</td><td>78.7</td><td>58.3</td><td>96.8</td><td>78.4</td><td>69.1</td></tr>
  ```
  *Analysis*: MinerU-VLM correctly added `<td colspan="2">` in the header row for the Model and Metric columns, maintaining all 11 columns across all rows!

### Error Case 3: Complete Layout Collapse in Paddle-Structure-V3 (`table_04`)
- **Paddle-Structure-V3 Output**:
  ```html
  <tr><td>Methods Naturalness Similarity MCD/(dB) CER/(%) WER/(%) logF0 PCC</td><td>AutoVC 2.42±0.13 2.80±0.19 6.87 32.69 47.09 0.656</td><td>...</td></tr>
  <tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
  ```
  *Analysis*: Traditional bounding-box OCR heuristics clustered text blocks across columns, packing entire columns into individual cells and leaving the rest of the table blank.

---

## 5. Architectural Findings & Best Practice Recommendations

1. **VLM End-to-End Models Outperform Modular Pipelines Dramatically**:
   - Both **MinerU-VLM** (9.62) and **Paddle-VL-1.5/1.6** (9.22 / 9.02) demonstrate superior structural understanding over pipeline-based architectures (**MinerU-Pipeline** 6.30, **Paddle-Structure-V3** 2.48).
   - End-to-end vision-language attention natively reasons about `colspan`, `rowspan`, and multi-column document flow without suffering from bounding-box segmentation errors.
   - For `MinerU-Pipeline`, while enabling `is_ocr: true` fixes font and plain text issues in other benchmark categories, its table parsing remains bottlenecked by classic heuristic cell-segmentation limitations, retaining vertical concatenation bugs and column misalignment.

2. **Model Tradeoffs**:
   - **Choose MinerU-VLM** as the premier model for complex academic tables, multi-level headers, wide tables, sub-tables, and intricate `rowspan` groupings.
   - **Choose Paddle-VL-1.5** when exact fidelity of specialized Unicode symbols (circled numerals ①②③, checkmarks/crossmarks) is critical, but beware of column truncation on stacked sub-tables.
