![](mineru-pipeline_images/355e2876e6274736e3456dbf5c3f4ddcf76d37ac6c0f0db16174e3a0a1f84413.jpg)  
Figure 2: Overview of our paralinguistic-aware speech recognition and generation pipeline.(1) A word-level human annotated dataset of verbal and non-verbal vocalizations is first constructed. (2) A paralinguistic-aware ASR model is trained to jointly transcribe verbal and non-verbal content. (3) This model is used to automatically annotate large-scale unlabeled speech. (4) The expanded dataset enables training a controllable and expressive TTS system that explicitly renders paralinguistic cues.

with [None] when fewer events are present. (3) Qwen-Audio (Chu et al. 2023): A Whisper-style encoder + Qwen-7B decoder trained on over 30 audio-text tasks. We finetune it using instruction-style prompts and sentence-level tag supervision. The prompt format is illustrated in Table 2.

![](mineru-pipeline_images/f295538c1f1b8bc7a779b09be33f7f4fa547af4acda4fa3e44dea0941fabe1d7.jpg)  
Table 2: Instruction prompt used for Qwen-Audio.

Results As shown in Table 3, SenseVoice achieves the best overall F1 score (0.73) on the NVSpeech\_test set, demonstrating the benefit of pseudo-labeled data and ASR-aware training. PANNs performs competitively with strong precision, confirming its strength in audio event detection.

## Paralinguistic Aware Speech Recognition

Experimental Setup We extend conventional ASR to a paralinguistic-aware ASR task by training models to transcribe both lexical content and paralinguistic vocalizations (PV) within a unified token sequence. Each model is provided with paired audio and word-level transcripts, where paralinguistic vocalizations are inserted as special tokens in the target sequence (e.g., “不知道[Breathing]，我没 想过”). This formulation enables the model to treat paralinguistic vocalizations as first-class decoding targets. Specifically, given input audio $x \in \mathbb { R } ^ { T \times F }$ and target label sequence $y = \{ y _ { 1 } , y _ { 2 } , . . . , y _ { L } \}$ , the model learns to minimize the CTC loss (Graves et al. 2006):

<table><tr><td>Model</td><td>Arch.</td><td>Precision↑</td><td>Recall↑</td><td>F1-score↑</td></tr><tr><td>PANNs</td><td>CNN</td><td>0.84</td><td>0.65</td><td>0.72</td></tr><tr><td>SenseVoice</td><td>Transformer</td><td>0.84</td><td>0.67</td><td>0.73</td></tr><tr><td>Qwen-Audio</td><td>LLM</td><td>0.79</td><td>0.56</td><td>0.61</td></tr></table>

Table 3: Paralinguistic Tagging Model Comparison

$$
\mathcal { L } _ { \mathrm { C T C } } = - \log P ( \boldsymbol { y } \mid \boldsymbol { x } ) = - \sum _ { \pi \in B ^ { - 1 } ( \boldsymbol { y } ) } P ( \pi \mid \boldsymbol { x } )\tag{2}
$$

where B is the CTC collapsing function and π denotes the alignment path. All models are finetuned on the NVSpeechhumandataset.

Evaluation We evaluate ASR models on two test sets. The in-domain testset, a held-out subset of the human-annotated corpus, covers diverse in-game contexts such as greetings, combat, and narrative dialogue. To assess generalization, we also introduce a human-annotated open-domain testset with spontaneous online content including talk shows, interviews, and sports commentary with different accents across different