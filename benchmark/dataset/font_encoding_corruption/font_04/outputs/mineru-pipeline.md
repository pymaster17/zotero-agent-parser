lip trill, trillo, belt) plus a “normal" indicating no specific technique, using one-hot encoding. For other datasets besides VocalSet, we only use “vibrato” and “normal" labels. Initially, we included more detailed style genres (e.g., rock, country, musical) and four emotion types (normal, happy, lyrical, and exaggerated), but found that overly detailed and inaccurate classifications confused the model, especially with a relatively small data scale. We retain these detailed labels in the released data for future research.

Our acoustic model uses data with manually annotated phonemeaudio alignment, including each phoneme's start time and duration in seconds. For datasets with only word-level alignment, a rulebased algorithm (detailed in Section 4.2.1) splits the word-level duration into phoneme-level durations. Performance MIDI information is added to the phoneme alignment, including each phoneme's corresponding note pitch (MIDI pitch numbers 1-127) and word boundaries (also performance MIDI note boundaries).

The score representation is a list of notes, each containing a MIDI pitch number (0 means rest note) and a duration in 32nd note units, which may differ in length from the phonemes. For instance, {(60, 4), (62, 4), (64, 8), (0, 16)} represents two eighth notes (C4 and D4) followed by a quarter note (E4) and a half note of rest. We also provide the alignment between notes and words in the score, allowing for one-to-many and many-to-one correspondences.

Lastly, singer information in the acoustic model is represented by a 256-dimensional speaker embedding vector [46]. However, we continue to use singer ID in expressive performance control models since performance control signals should be disentangled from voice timbre. The song's original dataset is described as a one-hot encoded ID vector.

## 3.3 Acoustic Feature Processing

We extract mel-spectrograms from 22.05 kHz audio using the Short-Time Fourier Transform (STFT) with a window size of 1024, FFT size of 1024, hop size of 256, and bin size of 80. To obtain amplitude envelopes (loudness), we calculate the root-mean-square (RMS) amplitude values from audio using the same STFT settings and convert them to decibels. A moving average window of frame size 30 is applied to smooth the amplitude curve.

To analyze accurate F0 curves from singing, we combine pYIN [33], PENN [34], and Parselmouth [18]. pYIN and Parselmouth are used to determine unvoiced parts (breaths, silence, consonants). For voiced parts, we choose the PENN result if it differs from Parselmouth or pYIN by no more than one semitone; otherwise, we select the Parselmouth result. Smoothing is applied to address common octave errors in high-frequency components.

## 4 Method

For each data segment (typically a musical phrase), our SVS system, ExpressiveSinger, takes score, lyrics, style tokens, and singer information as input and generates expressive and realistic singing in the audio waveform. As shown in Figure 1, the pipeline involves three main modules: (1) three expressive performance control models that generate three types of control signals: performance timing at phoneme level, amplitude envelopes, and F0 curves; (2) an acoustic model that generates the mel-spectrograms conditioning on performance control signals; (3) a vocoder to generate the waveform from mel-spectrograms and F0 curves.

![](mineru-pipeline_images/62c902826027fad4ec7d6ff9101056dee8259d686ce8b8df41080fbb3299747c.jpg)  
Figure 1: Pipeline of ExpressiveSinger.

## 4.1 Model Architecture

The three expressive control models and the acoustic model share a similar architecture inspired by Diffwave [25] and WaveNet [35], but with notable differences. We employ diffusion-based training and inference. In the training stage, diffusion process is defined as a Markov chain gradually converting real data x0 to whitened latent variable xT, with Gaussian transitions parameterized by a decreasing sequence $\alpha _ { 1 : T } \in ( 0 , 1 ] ^ { T }$ in $\operatorname { E q . } ( 1 )$ . We can also express $x _ { t }$ as a linear combination of $x _ { t - 1 }$ and a noise variable e in Eq.(2).

$$
q ( x _ { 1 : T } | x _ { 0 } ) = \prod _ { t = 1 } ^ { T } q ( x _ { t } | x _ { t - 1 } ) = \prod _ { t = 1 } ^ { T } N ( \sqrt { \frac { \alpha _ { t } } { \alpha _ { t - 1 } } } x _ { t - 1 } , ( 1 - \frac { \alpha _ { t } } { \alpha _ { t - 1 } } ) I ) ,
$$

$$
x _ { t } = \sqrt { \alpha _ { t } } x _ { t - 1 } + \sqrt { 1 - \alpha _ { t } } \epsilon , \quad \epsilon \sim N ( 0 , I )\tag{1}
$$

(2)

In the reverse process, instead of DDPM, we utilize Denoising Diffusion Implicit Models (DDIM) [42] which allows non-Markovian (implicit) generation and accelerates the inference. We select a subsequence τ out of $[ 1 , \cdots , T ]$ with length S and $\tau _ { S } = T _ { : }$ then reverse process denoising from xπ to x0 parameterized by θ is:

$$
\begin{array} { r l r } {  { p _ { \theta } ( x _ { 0 : T } ) = p _ { \theta } ( x _ { T } ) \prod _ { i = 1 } ^ { S } p _ { \theta } ^ { ( \tau _ { i } ) } ( x _ { \tau _ { i } - 1 } | x _ { \tau _ { i } } ) \times \prod _ { t \in \bar { \tau } } p _ { \theta } ^ { ( t ) } ( x _ { 0 } | x _ { t } ) , } } \\ & { } & { \mathrm { ~ w h e r e ~ } \quad p _ { \theta } ( x _ { T } ) = N ( 0 , I ) , \quad \bar { \tau } = [ 1 , \cdots , T ] \backslash \tau , } \end{array}\tag{3}
$$

Since $p _ { \theta } ^ { ( t ) } ( x _ { 0 } | x _ { t } )$ only involves in the variational objective, we are able to speedup sampling with fewer steps S rather than T. Similarly, we can express the closed form equation in DDIM as:

$$
x _ { \tau _ { i - 1 } } = \sqrt { \alpha _ { \tau _ { i - 1 } } } \left( \frac { x _ { \tau _ { i } } - \sqrt { 1 - \alpha _ { \tau _ { i } } } \epsilon _ { \theta } ( x _ { \tau _ { i } } ) } { \sqrt { \alpha _ { \tau _ { i } } } } \right) + \sqrt { 1 - \alpha _ { \tau _ { i - 1 } } } \epsilon _ { \theta } ( x _ { \tau _ { i } } ) ,\tag{4}
$$

Different from DDPM, in DDIM, the forward process becomes deterministic given $x _ { t - 1 }$ and x0, except for t = 1; and the generation also becomes a fixed procedure from latent variables.

Figure 2 illustrates the model architecture for predicting noise $\epsilon _ { \theta }$ at each diffusion step t. The input $x _ { t }$ varies depending on the