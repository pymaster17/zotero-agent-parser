enforces dissimilarity across transitions. This formulation penalizes minimal variation within sustained pitch regions while promoting sharper contrast at pitch change boundaries, thereby enhancing segment continuity and expressive phrasing in the synthesized output.

2) Soft Duration Loss: Inspired by recent advances in speech synthesis that emphasize the importance of temporal alignment and duration modeling [37], [63], we introduce a soft duration loss ${ \mathcal { L } } _ { \mathrm { d u r } }$ to enhance the rhythmic fidelity of frame-level pitch predictions. Prior works such as Fast-Speech [63] and XiaoiceSing [37] employ explicit duration predictors or auxiliary alignment modules to supervise temporal structures. While effective, these methods often introduce architectural overhead or struggle to generalize in expressive singing scenarios. In contrast, our approach provides a fully differentiable supervision signal by directly supervising the temporal distribution of pitch token probabilities using the softmax outputs of the model, without requiring any external duration modeling.

Given a symbolic duration sequence $\mathbf { m } ^ { d } = [ m _ { 1 } ^ { d } , \dots , m _ { S } ^ { d } ] .$ we normalize it into a frame-level allocation $\begin{array} { l l } { \mathbf { a } ^ { d } } & { = } \end{array}$ $[ a _ { 1 } ^ { d } , \ldots , a _ { S } ^ { d } ]$ , where each element is computed as $a _ { i } ^ { d } \ =$ $\left\lfloor { \frac { m _ { i } ^ { d } } { D } } \cdot L \right\rfloor$ , where $D = \sum _ { i = 1 } ^ { S } m _ { i } ^ { d }$ and L denotes the total number of frames. Let $\mathbf { p } \in \mathbb { R } ^ { \bar { L } \times \bar { C } }$ denote the predicted frame-level pitch token distribution obtained via softmax, where $C$ is the size of the pitch vocabulary. For each target pitch token $m _ { i } ^ { p }$ , we define its soft duration as the cumulative probability mass $\mathbf { p } _ { t } [ m _ { i } ^ { p } ]$ over its allocated segment of length $a _ { i } ^ { d } .$ The soft duration loss is given by

$$
\mathcal { L } _ { \mathrm { d u r } } = \sum _ { i = 1 } ^ { S } \left( \sum _ { t = T _ { i } } ^ { T _ { i } + a _ { i } ^ { d } - 1 } \mathbf { p } _ { t } [ m _ { i } ^ { p } ] - a _ { i } ^ { d } \right) ^ { 2 } ,\tag{8}
$$

where $T _ { i } = \sum _ { j = 1 } ^ { i - 1 } a _ { j } ^ { d }$ denotes the starting frame index for the ith pitch token.

This formulation encourages the model to allocate appropriate probability mass to each pitch token across time, thereby promoting temporally coherent and rhythmically faithful melody generation. The final training objective for the SVT module combines the cross-entropy loss, segment transition loss, and soft duration loss:

$$
{ \mathcal { L } } _ { \mathrm { S V T } } = { \mathcal { L } } _ { \mathrm { C E } } + \lambda _ { \mathrm { s e g } } \cdot { \mathcal { L } } _ { \mathrm { s e g } } + \lambda _ { \mathrm { d u r } } \cdot { \mathcal { L } } _ { \mathrm { d u r } } .\tag{9}
$$

## D. Training and Inference Procedures

We begin by training the Singing Voice Transcription (SVT) model to provide frame-level pitch supervision for subsequent Semantic-to-Acoustic (S2A) adaptation. The SVT model is optimized using a cross-entropy loss $\mathcal { L } _ { \mathrm { C E } }$ between the regulated pitch token sequence $\tilde { \mathbf { m } } ^ { p }$ and the acoustic token sequence a, thereby learning to predict temporally aligned pitch trajectories from acoustic inputs. Once trained, the SVT module is frozen to serve as a fixed auxiliary supervisor during S2A training.

We then fine-tune the S2A model built upon the MaskGCT framework [18], which leverages masked acoustic modeling for non-autoregressive generation. The training objective for the S2A model comprises three components: (1) the mask token prediction loss $\mathcal { L } _ { \mathrm { m a s k } }$ , which reconstructs randomly masked acoustic tokens from noisy inputs using a masked denoising objective; (2) a coarse-to-fine contrastive loss ${ \mathcal { L } } _ { \mathrm { C L } }$ composed of sequence-level $( \mathcal { L } _ { \mathrm { S C L } } )$ and frame-level $( \mathcal { L } _ { \mathrm { F C L } } )$ terms, to enforce consistency between the melody condition and generated acoustic tokens while mitigating prosody leakage from the prompt; and (3) an auxiliary SVT loss $\mathcal { L } _ { \mathrm { S V T } }$ , which encourages the predicted acoustic tokens to be rhythmically and melodically consistent with the SVT-inferred pitch contour. The fine-tuning algorithm for the S2A model is summarized in Algorithm 1. Each training sample ${ \bf x } _ { k } \in \mathtt { \Delta } B$ comprises a semantic sequence sk, a regulated pitch sequence $\tilde { \mathbf { m } } _ { k } ^ { p } ,$ and a time-aligned acoustic token sequence ${ \bf a } _ { k , t }$

Algorithm 1 Finetuning S2A with Contrastive Learning and   
SVT Supervision   
Require: S2A model parameters $\theta ;$ frozen SVT model $f _ { \mathrm { S V T } } ;$   
training set $\mathcal { D } ;$ loss weights λCL, λsvT, $\lambda _ { \mathrm { { m a s k } } } ;$ number of   
epochs $N ;$ learning rate η   
Ensure: Trained parameters θ   
1: for $i = 1$ to $N$ do   
2: Sample batch $B = \{ \mathbf { x } _ { 1 } , \ldots , \mathbf { x } _ { K } \}$ from D   
3: Split B into $\begin{array} { r c l } { S _ { A } ^ { g } } & { = } & { \left\{ { \bf x } _ { 1 } , \ldots , { \bf x } _ { K _ { g } } \right\} } \end{array}$ and $\begin{array} { r l } { S _ { A } ^ { f } } & { { } = } \end{array}$   
$\left\{ \mathbf { x } _ { K _ { g } + 1 } , \dotsc , \mathbf { x } _ { K } \right\}$   
4: Construct $\overset { \triangledown S _ { B } ^ { g } } { = } \bar { S } _ { A } ^ { g } , \overset { \triangledown S _ { B } ^ { f } } {  }  P ( \overset { \triangledown S _ { A } ^ { f } } { = } )$   
5: Define $B ^ { \prime }  \bar { S } _ { B } ^ { g } \cup \bar { S } _ { B } ^ { f }$   
6: $\mathbf { a } ^ { r } \xleftarrow { } \mathrm { P }$ romptGen(B), ar′ ← PromptGen(B')   
7: $\tilde { B } \gets B \cup \mathbf { a } ^ { r } , \tilde { B } ^ { \prime } \gets \tilde { B } ^ { \prime } \cup \mathbf { a } ^ { r ^ { \prime } }$   
8: Forward pass:   
9: $\mathbf { e } \gets \hat { f } _ { \mathrm { S 2 A } } ( \tilde { B } ) , \mathbf { e } ^ { \prime } \gets \hat { f } _ { \mathrm { S 2 A } } ( \tilde { B } ^ { \prime } )$   
10: Split e into $\mathbf { g } ^ { a } = \mathbf { e } _ { 1 : K _ { g } }$ and ${ \bf f } ^ { a } = { \bf e } _ { K _ { g } + 1 : K }$   
11: Split e' into $\mathbf { g } ^ { b } = \mathbf { e } _ { 1 : K _ { g } } ^ { \prime }$ and $\mathbf { f } ^ { b } = \mathbf { e } _ { K _ { g } + 1 : K } ^ { \prime }$   
12: ga ← AvgPool(ga), gb ← AvgPool $\left( \mathbf { g } ^ { b } \right)$   
13: Contrastive losses:   
14: Compute $\mathcal { L } _ { \mathrm { S C L } }$ from $\hat { \mathbf { g } } ^ { a }$ and $\hat { \mathbf { g } } ^ { b }$ according to (3)   
15: Compute $\mathcal { L } _ { \mathrm { F C L } }$ from ${ \bf f } ^ { a }$ and $\mathbf { f } ^ { b }$ according to (5)   
16: Compute ${ \mathcal { L } } _ { \mathrm { C L } }$ according to (6)   
17: Mask prediction and SVT loss:   
18: $\hat { \mathbf { a } } \gets f _ { \mathrm { h e a d } } ( \mathbf { f } ^ { a } )$   
19: $\mathcal { L } _ { \mathrm { m a s k } }  \mathrm { M a s k L o s s } ( \hat { \mathbf { a } } , \mathbf { a } )$   
20: $\hat { \mathbf { m } } ^ { p } \gets f _ { \mathrm { S V T } } ( \mathrm { S t o p G r a d } ( \hat { \mathbf { a } } ) )$   
21: Compute $\mathcal { L } _ { \mathrm { { S V T } } }$ from $\hat { \mathbf { m } } ^ { p }$ and $\tilde { \mathbf { m } } ^ { p }$ according to (9)   
22: Total loss and update:   
23: $\mathcal { L } \gets \lambda _ { \mathrm { C L } } \cdot \mathcal { L } _ { \mathrm { C L } } + \lambda _ { \mathrm { S V T } } \cdot \mathcal { L } _ { \mathrm { S V T } } + \lambda _ { \mathrm { m a s k } } \cdot \mathcal { L } _ { \mathrm { m a s k } }$   
24: $\theta  \theta - \eta \cdot \nabla _ { \theta } \mathcal { L }$   
25: end for

To improve adaptation efficiency and reduce overfitting, we apply Low-Rank Adaptation (LoRA) [64] to fine-tune the S2A model's diffusion estimator module, which is implemented using a DiffLlama-style architecture. LoRA introduces trainable low-rank matrices into the linear layers of pretrained models, enabling efficient fine-tuning by updating only a small subset of parameters while keeping the original weights frozen. This allows our model to retain prior knowledge from the TTS