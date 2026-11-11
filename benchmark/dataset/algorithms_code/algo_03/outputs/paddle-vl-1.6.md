enforces dissimilarity across transitions. This formulation penalizes minimal variation within sustained pitch regions while promoting sharper contrast at pitch change boundaries, thereby enhancing segment continuity and expressive phrasing in the synthesized output.

2) Soft Duration Loss: Inspired by recent advances in speech synthesis that emphasize the importance of temporal alignment and duration modeling [37], [63], we introduce a soft duration loss  $\mathcal{L}_{\mathrm{dur}}$ to enhance the rhythmic fidelity of frame-level pitch predictions. Prior works such as FastSpeech [63] and XiaoiceSing [37] employ explicit duration predictors or auxiliary alignment modules to supervise temporal structures. While effective, these methods often introduce architectural overhead or struggle to generalize in expressive singing scenarios. In contrast, our approach provides a fully differentiable supervision signal by directly supervising the temporal distribution of pitch token probabilities using the softmax outputs of the model, without requiring any external duration modeling.

Given a symbolic duration sequence  $\mathbf{m}^d = [m_1^d, \ldots, m_S^d]$, we normalize it into a frame-level allocation  $\mathbf{a}^d = [a_1^d, \ldots, a_S^d]$, where each element is computed as  $a_i^d = \left\lfloor \frac{m_i^d}{D} \cdot L \right\rfloor$, where  $D = \sum_{i=1}^{S} m_i^d$ and  $L$ denotes the total number of frames. Let  $\mathbf{p} \in \mathbb{R}^{L \times C}$ denote the predicted frame-level pitch token distribution obtained via softmax, where  $C$ is the size of the pitch vocabulary. For each target pitch token  $m_i^p$, we define its soft duration as the cumulative probability mass  $\mathbf{p}_t[m_i^p]$ over its allocated segment of length  $a_i^d$. The soft duration loss is given by

$$
\mathcal{L}_{\mathrm{d u r}}=\sum_{i=1}^{S}\left(\sum_{t=T_{i}}^{T_{i}+a_{i}^{d}-1}\mathbf{p}_{t}[m_{i}^{p}]-a_{i}^{d}\right)^{2},
$$

where  $T_{i}=\sum_{j=1}^{i-1}a_{j}^{d}$ denotes the starting frame index for the ith pitch token.

This formulation encourages the model to allocate appropriate probability mass to each pitch token across time, thereby promoting temporally coherent and rhythmically faithful melody generation. The final training objective for the SVT module combines the cross-entropy loss, segment transition loss, and soft duration loss:

$$
\mathcal{L}_{\mathrm{S V T}}=\mathcal{L}_{\mathrm{C E}}+\lambda_{\mathrm{s e g}}\cdot\mathcal{L}_{\mathrm{s e g}}+\lambda_{\mathrm{d u r}}\cdot\mathcal{L}_{\mathrm{d u r}}.
$$

### D. Training and Inference Procedures

We begin by training the Singing Voice Transcription (SVT) model to provide frame-level pitch supervision for subsequent Semantic-to-Acoustic (S2A) adaptation. The SVT model is optimized using a cross-entropy loss  $\mathcal{L}_{\mathrm{CE}}$ between the regulated pitch token sequence  $\tilde{\mathbf{m}}^{p}$ and the acoustic token sequence a, thereby learning to predict temporally aligned pitch trajectories from acoustic inputs. Once trained, the SVT module is frozen to serve as a fixed auxiliary supervisor during S2A training.

We then fine-tune the S2A model built upon the MaskGCT framework [18], which leverages masked acoustic modeling

Algorithm 1 Finetuning S2A with Contrastive Learning and SVT Supervision

Require: S2A model parameters $\theta$; frozen SVT model $f_{SVT}$; training set $\mathcal{D}$; loss weights $\lambda_{CL}$, $\lambda_{SVT}$, $\lambda_{mask}$; number of epochs $N$; learning rate $\eta$

Ensure: Trained parameters $\theta$

1: for $i=1$to$N$ do
2:     Sample batch $\mathcal{B}=\{\mathbf{x}_{1},\ldots,\mathbf{x}_{K}\}$from$\mathcal{D}$
3:     Split $\mathcal{B}$into$\mathcal{S}_{A}^{g}=\{\mathbf{x}_{1},\ldots,\mathbf{x}_{K_{g}}\}$and$\mathcal{S}_{A}^{f}=\{\mathbf{x}_{K_{g}+1},\ldots,\mathbf{x}_{K}\}$
4:     Construct $\mathcal{S}_{B}^{g}=\mathcal{S}_{A}^{g},\mathcal{S}_{B}^{f}\leftarrow P(\mathcal{S}_{A}^{f})$
5:     Define $\mathcal{B}^{\prime}\leftarrow\mathcal{S}_{B}^{g}\cup\mathcal{S}_{B}^{f}$
6:     $\mathbf{a}^{r}\leftarrow PromptGen(\mathcal{B}),\mathbf{a}^{r^{\prime}}\leftarrow PromptGen(\mathcal{B}^{\prime})$
7:     $\mathcal{B}\leftarrow\mathcal{B}\cup\mathbf{a}^{r},\mathcal{B}^{\prime}\leftarrow\mathcal{B}^{\prime}\cup\mathbf{a}^{r^{\prime}}$
8:     Forward pass:
9:     $\mathbf{e}\leftarrow\hat{f}_{S2A}(\mathcal{B}),\mathbf{e}^{\prime}\leftarrow\hat{f}_{S2A}(\mathcal{B}^{\prime})$
10:     Split $\mathbf{e}$into$\mathbf{g}^{a}=\mathbf{e}_{1:K_{g}}$and$\mathbf{f}^{a}=\mathbf{e}_{K_{g}+1:K}$
11:     Split $\mathbf{e}^{\prime}$into$\mathbf{g}^{b}=\mathbf{e}_{1:K_{g}}^{\prime}$and$\mathbf{f}^{b}=\mathbf{e}_{K_{g}+1:K}^{\prime}$
12:     $\hat{\mathbf{g}}^{a}\leftarrow AvgPool(\mathbf{g}^{a}),\hat{\mathbf{g}}^{b}\leftarrow AvgPool(\mathbf{g}^{b})$
13:     Contrastive losses:
14:     Compute $\mathcal{L}_{SCL}$from$\hat{\mathbf{g}}^{a}$and$\hat{\mathbf{g}}^{b}$ according to (3)
15:     Compute $\mathcal{L}_{FCL}$from$\mathbf{f}^{a}$and$\mathbf{f}^{b}$ according to (5)
16:     Compute $\mathcal{L}_{CL}$ according to (6)
17:     Mask prediction and SVT loss:
18:     $\hat{\mathbf{a}}\leftarrow f_{head}(\mathbf{f}^{a})$
19:     $\mathcal{L}_{mask}\leftarrow MaskLoss(\hat{\mathbf{a}},\mathbf{a})$
20:     $\hat{\mathbf{m}}^{p}\leftarrow f_{SVT}(StopGrad(\hat{\mathbf{a}}))$
21:     Compute $\mathcal{L}_{SVT}$from$\hat{\mathbf{m}}^{p}$and$\hat{\mathbf{m}}^{p}$ according to (9)
22:     Total loss and update:
23:     $\mathcal{L}\leftarrow\lambda_{CL}\cdot\mathcal{L}_{CL}+\lambda_{SVT}\cdot\mathcal{L}_{SVT}+\lambda_{mask}\cdot\mathcal{L}_{mask}$
24:     $\theta\leftarrow\theta-\eta\cdot\nabla_{\theta}\mathcal{L}$
25: end for

for non-autoregressive generation. The training objective for the S2A model comprises three components: (1) the mask token prediction loss  $\mathcal{L}_{\text{mask}}$, which reconstructs randomly masked acoustic tokens from noisy inputs using a masked denoising objective; (2) a coarse-to-fine contrastive loss  $\mathcal{L}_{\text{CL}}$, composed of sequence-level  $(\mathcal{L}_{\text{SCL}})$ and frame-level  $(\mathcal{L}_{\text{FCL}})$ terms, to enforce consistency between the melody condition and generated acoustic tokens while mitigating prosody leakage from the prompt; and (3) an auxiliary SVT loss  $\mathcal{L}_{\text{SVT}}$, which encourages the predicted acoustic tokens to be rhythmically and melodically consistent with the SVT-inferred pitch contour. The fine-tuning algorithm for the S2A model is summarized in Algorithm 1. Each training sample  $\mathbf{x}_k \in \mathcal{B}$ comprises a semantic sequence  $\mathbf{s}_k$, a regulated pitch sequence  $\tilde{\mathbf{m}}_k^p$, and a time-aligned acoustic token sequence  $\mathbf{a}_{k,t}$.

To improve adaptation efficiency and reduce overfitting, we apply Low-Rank Adaptation (LoRA) [64] to fine-tune the S2A model's diffusion estimator module, which is implemented using a DiffLlama-style architecture. LoRA introduces trainable low-rank matrices into the linear layers of pretrained models, enabling efficient fine-tuning by updating only a small subset of parameters while keeping the original weights frozen. This allows our model to retain prior knowledge from the TTS
