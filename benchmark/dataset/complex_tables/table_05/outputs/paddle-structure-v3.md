<html><body><table><thead><tr><td>Name AVQA COTA Oe OpenASQA SIFT-50M</td><td>Alignment Data × ×</td><td>Alignment Tasks - = Single</td><td>Task</td><td>Coverage 1 5 4 8 10 14 20</td><td>Modality Audio Coverage Type ① Collected ① Mixed ① iee ① Collected ① Collected ② Collected ③ Mixed</td><td>Sample Num. ∼57.3K ∼1.2M ∼5.0M ∼9.6M ~55.6M ~2.3M ∼25.5M</td><td>Duration (Hours) - - -</td></tr></thead><tbody><tr><td>SALMONN</td><td></td><td>Multiple Multiple Single</td><td></td><td></td><td></td><td></td><td>- = ∼4.4K ∼89.5K</td></tr><tr><td>LLaSO Corpus</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr></table></body></html>


Table 1: Comparison of public speech-language datasets and our LLaSO Corpus. For "Modality Coverage," ① means only text instruction with audio input, ② adds pure audio formats, and ③indicates full support, including audio instruction with text input."Audio Type" refers to whether the dataset is comprised of real recordings ("Collected"), synthetic data, or both ("Mixed").√/X indicate the presence or absence of released alignment data. 


![](paddle-structure-v3_images/img_in_chart_box_152_567_565_909.jpg)


Figure 2: Overview of LLaSO Corpus, comprising LLaSOAlign, LLaSO-Instruct, and LLaSO-Eval. It encompasses 25.5M audio-text pairs spanning 20 task types, including 18paralinguistic tasks, and supports linguistic, semantic, and paralinguistic abilities. Instances include both real (73%) and synthetic (27%) audio, covering multiple input combinations and tasks. Further statistics are detailed in Table 12.


## 3 LLaSO Corpus 

To support the development of LSLMs, we introduce the LLaSO Corpus, a comprehensive, modular benchmark suite.



### 3.1 Corpus Overview 

Inspired by practices in LVLMs, LLaSO comprises three tightly integrated components:

• LLaSO-Align: A large-scale corpus for aligning speech with semantic space through ASRbased supervision.



• LLaSO-Instruct: A multi-task instructiontuning dataset spanning linguistic, semantic,and paralinguistic tasks.



• LLaSO-Eval: A stratified benchmark designed for consistent evaluation across tasks.

These components together support the full training pipeline of LSLMs, modality alignment, instruction tuning, and evaluation (see Figure 2).

To advance LSLMs beyond vision-language paradigms, we anchor our benchmark design in two core properties of speech:

•  Inherent Paralinguistics: Speech conveys rich,essential information beyond words such as speaker identity, accent, emotion, and prosody.These paralinguistic cues are omnipresent and crucial for natural human communication.

• Flexible Modality Roles: In LSLMs, both audio and text can serve as inputs or instructions, enabling diverse interaction patterns e.g., audio-instruction with text input,text-instruction with audio input, or audioinstruction with audio input.



To better reflect the needs of real-world systems,we adopt a balanced task weighting approach that corrects for limitations in existing corpora:

• Semantic Tasks (8%): Intentionally underweighted, as their success often reflects language modeling capacity rather than speech understanding (Rouditchenko et al., 2025),and they are already well-represented (Gong et al., 2023b; Fang et al., 2025).

•Paralinguistic Tasks (40%): Prioritized to address their underrepresentation in current resources (Jiang et al., 2025; yu Huang et al.,2024). We ensure diversity by combining realworld metadata with synthetically generated variations.
