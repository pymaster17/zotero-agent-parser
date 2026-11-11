![](paddle-structure-v3_images/img_in_image_box_108_107_1113_597.jpg)


Figure 2: Overview of our paralinguistic-aware speech recognition and generation pipeline.(1) A word-level human annotated dataset of verbal and non-verbal vocalizations is first constructed. (2) A paralinguistic-aware ASR model is trained to jointly transcribe verbal and non-verbal content. (3) This model is used to automatically annotate large-scale unlabeled speech. (4) The expanded dataset enables training a controllable and expressive TTS system that explicitly renders paralinguistic cues.


with [None] when fewer events are present. (3) QwenAudio (Chu et al. 2023): A Whisper-style encoder + Qwen7B decoder trained on over 30 audio-text tasks. We finetune it using instruction-style prompts and sentence-level tag supervision. The prompt format is illustrated in Table 2.

Prompt for Paralinguistic Tagging:
<audio> Given an audio clip, identify the paralinguistic event from the following EVENT LABEL SET:{[Breathing]，[Crying]，[Laughter]，
[Shh]}
MUST follow this template:
The paralinguistic vocalizations detected are: { [EVENT 1],[EVENT2],..，[EVENTN]}
OR the paralinguistic vocalization detected in the audio clip is [None].

Table 2: Instruction prompt used for Qwen-Audio.


Results As shown in Table 3, SenseVoice achieves the best overall F1 score (0.73) on the NVSpeech_test set, demonstrating the benefit of pseudo-labeled data and ASR-aware training. PANNs performs competitively with strong precision, confirming its strength in audio event detection.

## Paralinguistic Aware Speech Recognition 

Experimental Setup We extend conventional ASR to a paralinguistic-aware ASR task by training models to transcribe both lexical contentand paralinguisticvocalizations 


<html><body><table><tr><td>Model PANNs SenseVoice Qwen-Audio</td><td>Arch. CNN Transformer LLM</td><td>Precision↑ 0.84 0.84 0.79</td><td>Recall↑ 0.65 0.67 0.56</td><td>F1-score↑ 0.72 0.73 0.61</td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr></table></body></html>


Table 3: Paralinguistic Tagging Model Comparison 


(PV) within a unified token sequence. Each model is provided with paired audio and word-level transcripts, where paralinguistic vocalizations are inserted as special tokens in the target sequence (e.g.,“不知道$[\mathtt{B r e a t h i n g}]$，我没想过"). This formulation enables the model to treat paralinguistic vocalizations as first-class decoding targets. Specifically, given input audio$x\in\mathbb{R}^{T\times F}$and target label sequence$y=\{y_{1},y_{2},...,y_{L}\}$ ,the model learns to minimize the CTC loss (Graves et al. 2006):

$$
\mathcal{L}_{\operatorname{C T C}}=-\operatorname{l o g}P(y\mid x)=-\sum_{\pi\in\mathcal{B}^{-1}(y)}P(\pi\mid x)
$$

where B is the CTC collapsing function and π denotes the alignment path. All models are finetuned on the NVSpeechhuman dataset.



Evaluation We evaluate ASR models on two test sets. The in-domain testset, a held-out subset of the human-annotated corpus, covers diverse in-game contexts such as greetings,combat, and narrative dialogue. To assess generalization, we also introduce a human-annotated open-domain testset with spontaneous online content including talk shows, interviews,and sports commentary with different accents across different
