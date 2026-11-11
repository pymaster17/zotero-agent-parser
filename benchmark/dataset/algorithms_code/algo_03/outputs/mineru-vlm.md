enforces dissimilarity across transitions. This formulation penalizes minimal variation within sustained pitch regions while promoting sharper contrast at pitch change boundaries, thereby enhancing segment continuity and expressive phrasing in the synthesized output.

2) Soft Duration Loss: Inspired by recent advances in speech synthesis that emphasize the importance of temporal alignment and duration modeling [37], [63], we introduce a soft duration loss $\mathcal{L}_{\mathrm{dur}}$ to enhance the rhythmic fidelity of frame-level pitch predictions. Prior works such as Fast-Speech [63] and XiaoiceSing [37] employ explicit duration predictors or auxiliary alignment modules to supervise temporal structures. While effective, these methods often introduce architectural overhead or struggle to generalize in expressive singing scenarios. In contrast, our approach provides a fully differentiable supervision signal by directly supervising the temporal distribution of pitch token probabilities using the softmax outputs of the model, without requiring any external duration modeling.

Given a symbolic duration sequence $m^{d} = [m_{1}^{d}, \ldots, m_{S}^{d}]$ , we normalize it into a frame-level allocation $a^{d} = [a_{1}^{d}, \ldots, a_{S}^{d}]$ , where each element is computed as $a_{i}^{d} = \left\lfloor \frac{m_{i}^{d}}{D} \cdot L \right\rfloor$ , where $D = \sum_{i=1}^{S} m_{i}^{d}$ and L denotes the total number of frames. Let $p \in R^{L \times C}$ denote the predicted frame-level pitch token distribution obtained via softmax, where C is the size of the pitch vocabulary. For each target pitch token $m_{i}^{p}$ , we define its soft duration as the cumulative probability mass $p_{t}[m_{i}^{p}]$ over its allocated segment of length $a_{i}^{d}$ . The soft duration loss is given by

$$
\mathcal {L} _ {\mathrm{dur}} = \sum_ {i = 1} ^ {S} \left(\sum_ {t = T _ {i}} ^ {T _ {i} + a _ {i} ^ {d} - 1} \mathbf {p} _ {t} [ m _ {i} ^ {p} ] - a _ {i} ^ {d}\right) ^ {2},\tag{8}
$$

where $T_{i} = \sum_{j=1}^{i-1} a_{j}^{d}$ denotes the starting frame index for the $i$ th pitch token.

This formulation encourages the model to allocate appropriate probability mass to each pitch token across time, thereby promoting temporally coherent and rhythmically faithful melody generation. The final training objective for the SVT module combines the cross-entropy loss, segment transition loss, and soft duration loss:

$$
\mathcal {L} _ {\mathrm{SVT}} = \mathcal {L} _ {\mathrm{CE}} + \lambda_ {\mathrm{seg}} \cdot \mathcal {L} _ {\mathrm{seg}} + \lambda_ {\mathrm{dur}} \cdot \mathcal {L} _ {\mathrm{dur}}.\tag{9}
$$

## D. Training and Inference Procedures

We begin by training the Singing Voice Transcription (SVT) model to provide frame-level pitch supervision for subsequent Semantic-to-Acoustic (S2A) adaptation. The SVT model is optimized using a cross-entropy loss $L_{CE}$ between the regulated pitch token sequence $\tilde{m}^{p}$ and the acoustic token sequence a, thereby learning to predict temporally aligned pitch trajectories from acoustic inputs. Once trained, the SVT module is frozen to serve as a fixed auxiliary supervisor during S2A training.

We then fine-tune the S2A model built upon the MaskGCT framework $[18]$ , which leverages masked acoustic modeling for non-autoregressive generation. The training objective for the S2A model comprises three components: (1) the mask token prediction loss $L_{mask}$ , which reconstructs randomly masked acoustic tokens from noisy inputs using a masked denoising objective; (2) a coarse-to-fine contrastive loss $L_{CL}$ , composed of sequence-level ( $L_{SCL}$ ) and frame-level ( $L_{FCL}$ ) terms, to enforce consistency between the melody condition and generated acoustic tokens while mitigating prosody leakage from the prompt; and (3) an auxiliary SVT loss $L_{SVT}$ , which encourages the predicted acoustic tokens to be rhythmically and melodically consistent with the SVT-inferred pitch contour. The fine-tuning algorithm for the S2A model is summarized in Algorithm 1. Each training sample $x_{k} \in B$ comprises a semantic sequence $s_{k}$ , a regulated pitch sequence $\tilde{m}_{k}^{p}$ , and a time-aligned acoustic token sequence $a_{k,t}$ .

<div class="mineru-algorithm" style="white-space: pre-wrap; font-family:monospace;">
Algorithm 1 Finetuning S2A with Contrastive Learning and SVT Supervision

Require: S2A model parameters $\theta$; frozen SVT model $f_{\text{SVT}}$; training set $\mathcal{D}$; loss weights $\lambda_{\text{CL}}, \lambda_{\text{SVT}}, \lambda_{\text{mask}}$; number of epochs $N$; learning rate $\eta$

Ensure: Trained parameters $\theta$

1: for $i = 1$ to $N$ do
2:    Sample batch $\mathcal{B} = \{\mathbf{x}_1, \ldots, \mathbf{x}_K\}$ from $\mathcal{D}$
3:    Split $\mathcal{B}$ into $\mathcal{S}_A^g = \{\mathbf{x}_1, \ldots, \mathbf{x}_{K_g}\}$ and $\mathcal{S}_A^f = \{\mathbf{x}_{K_g+1}, \ldots, \mathbf{x}_K\}$
4:    Construct $\mathcal{S}_B^g = \mathcal{S}_A^g, \mathcal{S}_B^f \leftarrow P(\mathcal{S}_A^f)$
5:    Define $\mathcal{B}' \leftarrow \mathcal{S}_B^g \cup \mathcal{S}_B^f$
6:    $\mathbf{a}^r \leftarrow \text{PromptGen}(\mathcal{B}), \mathbf{a}^{r'} \leftarrow \text{PromptGen}(\mathcal{B}')$
7:    $\tilde{\mathcal{B}} \leftarrow \mathcal{B} \cup \mathbf{a}^r, \tilde{\mathcal{B}}' \leftarrow \mathcal{B}' \cup \mathbf{a}^{r'}$
8:    Forward pass:
9:    $\mathbf{e} \leftarrow \hat{f}_{\text{S2A}}(\tilde{\mathcal{B}}), \mathbf{e}' \leftarrow \hat{f}_{\text{S2A}}(\tilde{\mathcal{B}}')$
10:    Split e into $\mathbf{g}^a = \mathbf{e}_{1:K_g}$ and $\mathbf{f}^a = \mathbf{e}_{K_g+1:K}$
11:    Split e' into $\mathbf{g}^b = \mathbf{e}_{1:K_g}'$ and $\mathbf{f}^b = \mathbf{e}_{K_g+1:K}'$
12:    $\hat{\mathbf{g}}^a \leftarrow \text{AvgPool}(\mathbf{g}^a), \hat{\mathbf{g}}^b \leftarrow \text{AvgPool}(\mathbf{g}^b)$
13:    Contrastive losses:
14:    Compute $\mathcal{L}_{\text{SCL}}$ from $\hat{\mathbf{g}}^a$ and $\hat{\mathbf{g}}^b$ according to (3)
15:    Compute $\mathcal{L}_{\text{FCL}}$ from $\mathbf{f}^a$ and $\mathbf{f}^b$ according to (5)
16:    Compute $\mathcal{L}_{\text{CL}}$ according to (6)
17:    Mask prediction and SVT loss:
18:    $\hat{\mathbf{a}} \leftarrow f_{\text{head}}(\mathbf{f}^a)$
19:    $\mathcal{L}_{\text{mask}} \leftarrow \text{MaskLoss}(\hat{\mathbf{a}}, \mathbf{a})$
20:    $\hat{\mathbf{m}}^p \leftarrow f_{\text{SVT}}(\text{StopGrad}(\hat{\mathbf{a}}))$
21:    Compute $\mathcal{L}_{\text{SVT}}$ from $\hat{\mathbf{m}}^p$ and $\tilde{\mathbf{m}}^p$ according to (9)
22:    Total loss and update:
23:    $\mathcal{L} \leftarrow \lambda_{\text{CL}} \cdot \mathcal{L}_{\text{CL}} + \lambda_{\text{SVT}} \cdot \mathcal{L}_{\text{SVT}} + \lambda_{\text{mask}} \cdot \mathcal{L}_{\text{mask}}$
24:    $\theta \leftarrow \theta - \eta \cdot \nabla_\theta \mathcal{L}$
25: end for
</div>

To improve adaptation efficiency and reduce overfitting, we apply Low-Rank Adaptation (LoRA) [64] to fine-tune the S2A model's diffusion estimator module, which is implemented using a DiffLlama-style architecture. LoRA introduces trainable low-rank matrices into the linear layers of pretrained models, enabling efficient fine-tuning by updating only a small subset of parameters while keeping the original weights frozen. This allows our model to retain prior knowledge from the TTS