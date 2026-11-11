2023, Liu et al., 2024a, Ye et al., 2024]. Specifically, we utilized X-Codec [Ye et al., 2024] as our off-the-shelf audio tokenizer. We employed a general-purpose version of X-Codec, trained on a mixture of 200k hours of 16 kHz audio with a ratio of music : speech : audio effects = 1: 1: 0.05.The X-Codec tokenizer fuses a 100M-parameter HuBERT-based universal semantic representation into the codec latent space. It has a 50Hz frame rate, consists of 12 RVQ layers, each with a codebook size of 1024. For this study, we used only the first 8 layers, as including more layers did not yield noticeable quality improvements. Notably, codebook-0 alone captures rich semantic information such as melody and vocal content, which are critical for our task.

Vocabulary Expansion and Special Tokens. We expand the SentencePiece tokenizer vocabulary to support multiple audio tokenizers and special tokens. Specifically, we include Encodec-32khz-music [Défossez et al., 2022, Copet et al., 2023b], HiFi-Codec-universal [Yang et al., 2023a,b], X-Codec-general [Ye et al., 2024], and Semanticodec-100tps [Liu et al., 2024a].



For special tokens, we introduce the following: <EOD> represents the end of a document, <SOA>denotes the start of audio, and <EOA> signifies the end of audio. Additionally, stage indicators,<stage_1> and <stage_2>, mark the beginning of Stage 1 and Stage 2 tokens, respectively.Tokenizer type indicators specify the corresponding tokenizer types, which are inserted between <SOA> and the actual audio token IDs. Note that stage indicators are only used in residual modeling and positioned between <SoA> and the tokenizer type indicator.

Light-weight Upsampling Module. To achieve better perceptual audio quality, we upsample the reconstructed 16kHz audio to 44.1kHz. For this, we utilize a light-weight upsampling vocoder adapting Vocos [Siuzdak, 2023] to predict the higher-frequency components. To enhance the robustness of the upsampler, we apply codebook dropout randomly and introduce a small amount of Gaussian noise during training.



### 4. Training and Inference Strategies 

#### 4.1. Scaling Up Stage-1 Pre-Training 

##### 4.1.1. Multitask Learning 

Conditional lyrics-to-song data are inherently scarce, as most available music data exist in an unconditional format. Our preliminary experiments show that large models tend to overfit to dominant learning signal10, making it difficult for them to adhere to control signals when pre-training is predominantly driven by unconditional data.



To address this, we propose a multitask pre-training approach that facilitates knowledge transfer from auxiliary tasks to enhance lyrics-to-song generation.We decompose the essential capabilities required for 

Table 2. Decomposition of Lyrics-to-Song Generation Capabilities 



<html><body><table><tr><td>Essential Capabilities 1) Modeling of Human Vocal 2) Modeling of Instrumental 3) Joint Modeling of Vocal and Instrumental</td></tr><tr><td>4) Aligning Cross-Modal/Same-Modal Controls (lyrics, style, structure, in-context learning)</td></tr><tr><td></td></tr><tr><td></td></tr></table></body></html>


this task into the four key components listed in Table 2. These components serve as guiding principles for our multitask setup, which includes:

Text-to-Speech. Establishing alignment between linguistic control and human vocalization necessitates the use of speech data paired with text transcripts. This task is essential for enabling lyric-following capabilities, as discussed in capabilities 4) and 1). Omitting this task results in ineffective lyric control when training on in-the-wild data.



TTS data primarily consists of short-form speech, typically under 20 seconds, which is significantly shorter than music tracks. To mitigate this sequence length mismatch, text-speech pairs are sequentially concatenated to form full-context sequences. Additionally, the task instruction Generate speech: is prepended to transcripts with a dropout rate of 50% to enhance robustness.
