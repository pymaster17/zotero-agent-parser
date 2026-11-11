<table><tr><td>Name</td><td>Alignment Data</td><td>Alignment Tasks</td><td>Task Coverage</td><td>Modality Coverage</td><td>Audio Type</td><td>Sample Num.</td><td>Duration (Hours)</td></tr><tr><td>AVQA</td><td>✗</td><td>-</td><td>1</td><td>①</td><td>Collected</td><td>~57.3K</td><td>-</td></tr><tr><td>COTA</td><td>✗</td><td>-</td><td>5</td><td>①</td><td>Mixed</td><td>~1.2M</td><td>-</td></tr><tr><td>OpenAQA</td><td>✓</td><td>Multiple</td><td>4</td><td>①</td><td>Collected</td><td>~5.0M</td><td>-</td></tr><tr><td>OpenASQA</td><td>✓</td><td>Single</td><td>8</td><td>①</td><td>Collected</td><td>~9.6M</td><td>-</td></tr><tr><td>SIFT-50M</td><td>✓</td><td>Multiple</td><td>10</td><td>①</td><td>Collected</td><td>~55.6M</td><td>-</td></tr><tr><td>SALMONN</td><td>✓</td><td>Multiple</td><td>14</td><td>②</td><td>Collected</td><td>~2.3M</td><td>~4.4K</td></tr><tr><td>LLaSO Corpus</td><td>✓</td><td>Single</td><td>20</td><td>③</td><td>Mixed</td><td>~25.5M</td><td>~89.5K</td></tr></table>

Table 1: Comparison of public speech-language datasets and our LLaSO Corpus. For “Modality Coverage,”  ${}^{①}$ means only text instruction with audio input,  ${}^{②}$ adds pure audio formats, and  ${}^{③}$ indicates full support, including audio instruction with text input. “Audio Type” refers to whether the dataset is comprised of real recordings (“Collected”), synthetic data, or both (“Mixed”).  $\checkmark/\times$ indicate the presence or absence of released alignment data.


![](paddle-vl-1.5_images/img_in_chart_box_153_564_570_907.jpg)


Figure 2: Overview of LLaSO Corpus, comprising LLaSO-Align, LLaSO-Instruct, and LLaSO-Eval. It encompasses 25.5M audio-text pairs spanning 20 task types, including 18 paralinguistic tasks, and supports linguistic, semantic, and paralinguistic abilities. Instances include both real (73%) and synthetic (27%) audio, covering multiple input combinations and tasks. Further statistics are detailed in Table 12.


## 3 LLaSO Corpus

To support the development of LSLMs, we introduce the LLaSO Corpus, a comprehensive, modular benchmark suite.

Inspired by practices in LVLMs, LLaSO comprises three tightly integrated components:

### 3.1 Corpus Overview

• LLaSO-Align: A large-scale corpus for aligning speech with semantic space through ASR-based supervision.

• LLaSO-Instruct: A multi-task instruction-tuning dataset spanning linguistic, semantic, and paralinguistic tasks.

• LLaSO-Eval: A stratified benchmark designed for consistent evaluation across tasks.



These components together support the full training pipeline of LSLMs, modality alignment, instruction tuning, and evaluation (see Figure 2).

To advance LSLMs beyond vision-language paradigms, we anchor our benchmark design in two core properties of speech:

• Inherent Paralinguistics: Speech conveys rich, essential information beyond words such as speaker identity, accent, emotion, and prosody. These paralinguistic cues are omnipresent and crucial for natural human communication.

• Flexible Modality Roles: In LSLMs, both audio and text can serve as inputs or instructions, enabling diverse interaction patterns e.g., audio-instruction with text input, text-instruction with audio input, or audio-instruction with audio input.

To better reflect the needs of real-world systems, we adopt a balanced task weighting approach that corrects for limitations in existing corpora:

• Semantic Tasks (8%): Intentionally under-weighted, as their success often reflects language modeling capacity rather than speech understanding (Rouditchenko et al., 2025), and they are already well-represented (Gong et al., 2023b; Fang et al., 2025).

• Paralinguistic Tasks (40%): Prioritized to address their underrepresentation in current resources (Jiang et al., 2025; yu Huang et al., 2024). We ensure diversity by combining real-world metadata with synthetically generated variations.
