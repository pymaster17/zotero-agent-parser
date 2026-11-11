# 学术论文复杂版面解析基准评测报告（Zotero Agent Parser Benchmark）

> 自动生成自 SQLite 数据库 [`benchmark.db`](benchmark.db)（更新时间：2026-11-11T02:34:22Z）

## 1. 全局模型总榜（0–10 分制）

| 排名 | 模型 ID | 服务商与说明 | 算法伪代码与代码块<br>`algorithms_code` | 复杂表格<br>`complex_tables` | 密集数学公式与定理推导<br>`dense_formulas` | 双栏/多栏复杂图文混排<br>`multicolumn_figures` | 带框Prompt表与定性对比表<br>`prompt_qualitative_tables` | **总均分** |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **`mineru-vlm`** | MinerU 云端 v4 API (vlm + 强制全文 OCR，默认) | 7.20 | 9.62 | 9.64 | 9.20 | 3.45 | **7.82** |
| **2** | **`paddle-vl-1.5`** | 百度飞桨星河 API (PaddleOCR-VL-1.5，默认) | 5.00 | 9.22 | 7.38 | 8.20 | 5.45 | **7.05** |
| **3** | **`paddle-vl-1.6`** | 百度飞桨星河 API (PaddleOCR-VL-1.6) | 4.80 | 9.02 | 7.55 | 8.20 | 5.34 | **6.98** |
| **4** | **`mineru-pipeline`** | MinerU 云端 v4 API (pipeline 传统级联模型 + 强制全文 OCR) | 5.80 | 6.30 | 9.30 | 8.70 | 3.45 | **6.71** |
| **5** | **`paddle-structure-v3`** | 百度飞桨星河 API (PP-StructureV3 传统级联产线) | 3.40 | 2.48 | 5.47 | 4.80 | 6.89 | **4.61** |

---

## 2. 各类别样本得分明细

### 算法伪代码与代码块（`algorithms_code`）
- **版面特征**：Algorithm 浮动体、带行号代码块、含特殊控制 token (<|im_start|>) 或 JSON 的 Prompt 模板框
- **详细视觉分析报告**：[dataset/algorithms_code/eval_report.md](dataset/algorithms_code/eval_report.md)

| 样本 ID | 来源 PDF (Key & Page) | 版面挑战简述 | `mineru-vlm` | `paddle-vl-1.5` | `paddle-vl-1.6` | `mineru-pipeline` | `paddle-structure-v3` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`algo_01`](dataset/algorithms_code/algo_01/source.png) | `RBJEF8W4` p.27 | Two prompt listing floats (Figure 9 & Figure 10) featuring special con… | 4.50 | 5.00 | 3.50 | 5.50 | 7.00 |
| [`algo_02`](dataset/algorithms_code/algo_02/source.png) | `4DHCIU4S` p.31 | Dual algorithm presentation on single page: formal LaTeX Algorithm 2 b… | 9.50 | 8.00 | 8.00 | 5.50 | 2.00 |
| [`algo_03`](dataset/algorithms_code/algo_03/source.png) | `3CZYPMYR` p.7 | Two-column layout containing a dense 25-step Algorithm 1 float with bo… | 9.50 | 6.00 | 6.50 | 7.00 | 3.00 |
| [`algo_04`](dataset/algorithms_code/algo_04/source.png) | `5G7FPPPQ` p.5 | Two-column paper containing Figure 4: an LLM agent reflective-retry ex… | 9.50 | 3.00 | 3.00 | 8.00 | 2.00 |
| [`algo_05`](dataset/algorithms_code/algo_05/source.png) | `86WPKWDT` p.13 | Formatted prompt box with pill title header, containing nested Markdow… | 3.00 | 3.00 | 3.00 | 3.00 | 3.00 |

### 复杂表格（`complex_tables`）
- **版面特征**：跨栏大表、多层表头、合并单元格 rowspan/colspan、密集数值与特殊符号对比表
- **详细视觉分析报告**：[dataset/complex_tables/eval_report.md](dataset/complex_tables/eval_report.md)

| 样本 ID | 来源 PDF (Key & Page) | 版面挑战简述 | `mineru-vlm` | `paddle-vl-1.5` | `paddle-vl-1.6` | `mineru-pipeline` | `paddle-structure-v3` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`table_01`](dataset/complex_tables/table_01/source.png) | `5ZAHCFHC` p.4 | Spanning two-column Table 1 with 2-level hierarchical headers (Objecti… | 9.90 | 9.50 | 9.00 | 4.50 | 3.50 |
| [`table_02`](dataset/complex_tables/table_02/source.png) | `6DJBF3K8` p.23 | Massive 21-column wide spanning Table 10 with 2-level hierarchical hea… | 9.70 | 9.70 | 9.70 | 4.50 | 2.50 |
| [`table_03`](dataset/complex_tables/table_03/source.png) | `5U2636KD` p.7 | Stacked sub-tables (a) Zero-shot and (b) Five-shot across 9 benchmark … | 9.50 | 7.80 | 7.50 | 6.70 | 2.80 |
| [`table_04`](dataset/complex_tables/table_04/source.png) | `5FUIUHVS` p.4 | Full-width 10-column spanning table across two-column layout, featurin… | 9.70 | 9.30 | 9.10 | 8.30 | 1.80 |
| [`table_05`](dataset/complex_tables/table_05/source.png) | `7JJSGP8A` p.3 | Full-width dataset comparison table with colored unicode checkmarks (✓… | 9.30 | 9.80 | 9.80 | 7.50 | 1.80 |

### 密集数学公式与定理推导（`dense_formulas`）
- **版面特征**：多行对齐公式、分段函数 cases、矩阵与积分、定理证明推导、复杂上下标与算子
- **详细视觉分析报告**：[dataset/dense_formulas/eval_report.md](dataset/dense_formulas/eval_report.md)

| 样本 ID | 来源 PDF (Key & Page) | 版面挑战简述 | `mineru-vlm` | `paddle-vl-1.5` | `paddle-vl-1.6` | `mineru-pipeline` | `paddle-structure-v3` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`formula_01`](dataset/dense_formulas/formula_01/source.png) | `8CFPV7EW` p.16 | Appendix formal theorem restatement and multi-step analytical proof wi… | 9.70 | 7.43 | 7.70 | 9.43 | 5.17 |
| [`formula_02`](dataset/dense_formulas/formula_02/source.png) | `4KSUUFMX` p.3 | Dense two-column generative diffusion derivations with multi-line vari… | 9.73 | 6.67 | 6.73 | 9.23 | 6.43 |
| [`formula_03`](dataset/dense_formulas/formula_03/source.png) | `7IDEJIWA` p.3 | Dense multi-head attention matrix algebra, layer normalizations, trans… | 9.43 | 7.60 | 7.80 | 9.03 | 5.43 |
| [`formula_04`](dataset/dense_formulas/formula_04/source.png) | `3FFZC4N5` p.5 | Multi-branch piecewise case functions with large braces, Lemma with im… | 9.67 | 7.67 | 7.73 | 9.23 | 4.83 |
| [`formula_05`](dataset/dense_formulas/formula_05/source.png) | `295EYKWV` p.4 | Full-page two-column hierarchical variational Bayes with 12 numbered e… | 9.67 | 7.53 | 7.80 | 9.57 | 5.47 |

### 双栏/多栏复杂图文混排（`multicolumn_figures`）
- **版面特征**：多子图网格 (a)-(h)、跨栏架构图、非对称多图分布、图文与公式/窄表紧密交错
- **详细视觉分析报告**：[dataset/multicolumn_figures/eval_report.md](dataset/multicolumn_figures/eval_report.md)

| 样本 ID | 来源 PDF (Key & Page) | 版面挑战简述 | `mineru-vlm` | `paddle-vl-1.5` | `paddle-vl-1.6` | `mineru-pipeline` | `paddle-structure-v3` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`fig_01`](dataset/multicolumn_figures/fig_01/source.png) | `5FUIUHVS` p.2 | Symmetric dual-column independent figures at column tops (Fig 1 on lef… | 9.50 | 8.50 | 8.50 | 8.50 | 6.00 |
| [`fig_02`](dataset/multicolumn_figures/fig_02/source.png) | `5RA5D7FA` p.3 | Side-by-side 8-panel subfigure grids (Fig 1 and Fig 2, 16 subplots tot… | 9.50 | 4.50 | 4.50 | 9.50 | 2.00 |
| [`fig_03`](dataset/multicolumn_figures/fig_03/source.png) | `75VA93HX` p.5 | Two stacked cross-column multi-panel figures (Fig 4 with 4 subgraphs +… | 9.50 | 9.50 | 9.50 | 8.00 | 4.00 |
| [`fig_04`](dataset/multicolumn_figures/fig_04/source.png) | `389G3CIB` p.3 | Cross-column multi-module neural architecture diagram (Spiking DDPM & … | 9.50 | 9.00 | 9.00 | 9.50 | 8.00 |
| [`fig_05`](dataset/multicolumn_figures/fig_05/source.png) | `7YPR5QKN` p.6 | Asymmetric multi-figure column placement: left column embeds Fig 3 and… | 8.00 | 9.50 | 9.50 | 8.00 | 4.00 |

### 带框Prompt表与定性对比表（`prompt_qualitative_tables`）
- **版面特征**：带底色/边框的System Prompt表格、多栏定性对比表、热力图表格（易被误判为图片丢弃文字）
- **详细视觉分析报告**：[dataset/prompt_qualitative_tables/eval_report.md](dataset/prompt_qualitative_tables/eval_report.md)

| 样本 ID | 来源 PDF (Key & Page) | 版面挑战简述 | `mineru-vlm` | `paddle-vl-1.5` | `paddle-vl-1.6` | `mineru-pipeline` | `paddle-structure-v3` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`ptable_01`](dataset/prompt_qualitative_tables/ptable_01/source.png) | `3THQ9VV2` p.4 | NVSpeech p.4: Table 2 (Instruction prompt used for Qwen-Audio) 跨栏带框长Pr… | 2.98 | 2.98 | 2.98 | 2.98 | 8.43 |
| [`ptable_02`](dataset/prompt_qualitative_tables/ptable_02/source.png) | `4EU3PNSQ` p.6 | VITA p.6: Table 2 (System prompts for image/video/text input) 带底色多行Sys… | 2.50 | 9.40 | 8.88 | 2.50 | 7.85 |
| [`ptable_03`](dataset/prompt_qualitative_tables/ptable_03/source.png) | `4UB6GPAG` p.4 | LyricWhiz p.4: Table 1 (Instruction prompt for GPT-4 contextualized po… | 3.65 | 3.45 | 3.45 | 3.65 | 8.05 |
| [`ptable_04`](dataset/prompt_qualitative_tables/ptable_04/source.png) | `5XM2D6BH` p.12 | YuE p.12: Table 2 (Decomposition of Lyrics-to-Song Generation Capabili… | 5.62 | 8.90 | 8.90 | 5.62 | 7.62 |
| [`ptable_05`](dataset/prompt_qualitative_tables/ptable_05/source.png) | `LUGMVXJC` p.30 | Wan p.30: Table 7 (Win rate gap of I2V models) 高饱和度热力图着色数值表易被当成图片整表丢弃 | 2.50 | 2.50 | 2.50 | 2.50 | 2.50 |

