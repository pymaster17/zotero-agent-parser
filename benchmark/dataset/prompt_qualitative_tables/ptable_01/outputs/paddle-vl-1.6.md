![](paddle-vl-1.6_images/img_in_image_box_107_108_1115_598.jpg)


Figure 2: Overview of our paralinguistic-aware speech recognition and generation pipeline. (1) A word-level human annotated dataset of verbal and non-verbal vocalizations is first constructed. (2) A paralinguistic-aware ASR model is trained to jointly transcribe verbal and non-verbal content. (3) This model is used to automatically annotate large-scale unlabeled speech. (4) The expanded dataset enables training a controllable and expressive TTS system that explicitly renders paralinguistic cues.


with [None] when fewer events are present. (3) Qwen-Audio (Chu et al. 2023): A Whisper-style encoder + Qwen7B decoder trained on over 30 audio-text tasks. We finetune it using instruction-style prompts and sentence-level tag supervision. The prompt format is illustrated in Table 2.

![](paddle-vl-1.6_images/img_in_image_box_106_855_585_1090.jpg)


Table 2: Instruction prompt used for Qwen-Audio.


Results As shown in Table 3, SenseVoice achieves the best overall F1 score (0.73) on the NVSpeech_test set, demonstrating the benefit of pseudo-labeled data and ASR-aware training. PANNs performs competitively with strong precision, confirming its strength in audio event detection.

## Paralinguistic Aware Speech Recognition

Experimental Setup We extend conventional ASR to a paralinguistic-aware ASR task by training models to transcribe both lexical content and paralinguistic vocalizations


<table><tr><td>Model</td><td>Arch.</td><td>Precision $\uparrow$</td><td>Recall $\uparrow$</td><td>F1-score $\uparrow$</td></tr><tr><td>PANNs</td><td>CNN</td><td>0.84</td><td>0.65</td><td>0.72</td></tr><tr><td>SenseVoice</td><td>Transformer</td><td>0.84</td><td>0.67</td><td>0.73</td></tr><tr><td>Qwen-Audio</td><td>LLM</td><td>0.79</td><td>0.56</td><td>0.61</td></tr></table>

Table 3: Paralinguistic Tagging Model Comparison


(PV) within a unified token sequence. Each model is provided with paired audio and word-level transcripts, where paralinguistic vocalizations are inserted as special tokens in the target sequence (e.g., “不知道 [Breathing], 我没想过”). This formulation enables the model to treat paralinguistic vocalizations as first-class decoding targets. Specifically, given input audio  $x \in \mathbb{R}^{T \times F}$ and target label sequence  $y = \{y_1, y_2, ..., y_L\}$, the model learns to minimize the CTC loss (Graves et al. 2006):

$$
\mathcal{L}_{\mathrm{CTC}}=-\log P(y\mid x)=-\sum_{\pi\in\mathcal{B}^{-1}(y)}P(\pi\mid x)
$$

where  $\mathcal{B}$ is the CTC collapsing function and  $\pi$ denotes the alignment path. All models are finetuned on the NVSpeech $_{human}$ dataset.

Evaluation We evaluate ASR models on two test sets. The in-domain testset, a held-out subset of the human-annotated corpus, covers diverse in-game contexts such as greetings, combat, and narrative dialogue. To assess generalization, we also introduce a human-annotated open-domain testset with spontaneous online content including talk shows, interviews, and sports commentary with different accents across different
