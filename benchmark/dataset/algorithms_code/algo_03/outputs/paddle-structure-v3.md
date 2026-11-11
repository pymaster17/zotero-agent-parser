enforces dissimilarity across transitions. This formulation penalizes minimal variation within sustained pitch regions while promoting sharper contrast at pitch change boundaries, thereby enhancing segment continuity and expressive phrasing in the synthesized output.



2) Soft Duration Loss: Inspired by recent advances in speech synthesis that emphasize the importance of temporal alignment and duration modeling [37], [63], we introduce a soft duration loss $\mathcal{L}_{\tt d u r}$ to enhance the rhythmic fidelity of frame-level pitch predictions. Prior works such as FastSpeech [63] and XiaoiceSing [37] employ explicit duration predictors or auxiliary alignment modules to supervise temporal structures. While effective, these methods often introduce architectural overhead or struggle to generalize in expressive singing scenarios. In contrast, our approach provides a fully differentiable supervision signal by directly supervising the temporal distribution of pitch token probabilities using the softmax outputs of the model, without requiring any external duration modeling.



Given a symbolic duration sequence $\mathbf{m}^{d}=[m_{1}^{d},\ldots,m_{S}^{d}]$we normalize it into a frame-level allocation$\mathbf{a}^{d}\quad\tilde{\mathbf{\Phi}}=\mathbf{\Phi}$ $[a_{1}^{d},\ldots,a_{S}^{d}]$,where each element is computed as$a_{i}^{d}=$ $\left\lceil{\frac{m_{i}^{d}}{D}}\cdot L\right\rceil$, where$D=\sum_{i=1}^{S}m_{i}^{d}$and L denotes the total number of frames. Let$\mathbf{p}\in\mathbb{R}^{\overleftarrow{L\times C}}$denote the predicted frame-level pitch token distribution obtained via softmax, where C is the size of the pitch vocabulary. For each target pitch token$m_{i}^{p}$,we define its soft duration as the cumulative probability mass$\mathbf{p}_{t}[m_{i}^{p}]$over its allocated segment of length$a_{i}^{d}$ . The soft duration loss is given by 



$$
\mathcal{L}_{\mathsf{d u r}}=\sum_{i=1}^{S}\left(\sum_{t=T_{i}}^{T_{i}+a_{i}^{d}-1}\mathbf{p}_{t}[m_{i}^{p}]-a_{i}^{d}\right)^{2},
$$

where $T_{i}=\sum_{j=1}^{i-1}a_{j}^{d}$ denotes the starting frame index for the ith pitch token.



This formulation encourages the model to allocate appropriate probability mass to each pitch token across time,thereby promoting temporally coherent and rhythmically faithful melody generation. The final training objective for the SVT module combines the cross-entropy loss, segment transition loss, and soft duration loss:

$$
\mathcal{L}_{\mathrm{S V T}}=\mathcal{L}_{\mathrm{C E}}+\lambda_{\mathrm{s e g}}\cdot\mathcal{L}_{\mathrm{s e g}}+\lambda_{\mathrm{d u r}}\cdot\mathcal{L}_{\mathrm{d u r}}.
$$

### D. Training and Inference Procedures 

We begin by training the Singing Voice Transcription (SVT)model to provide frame-level pitch supervision for subsequent Semantic-to-Acoustic (S2A) adaptation. The SVT model is optimized using a cross-entropy loss $\mathcal{L}_{\mathrm{C E}}$between the regulated pitch token sequence$\tilde{\mathbf{m}}^{p}$ and the acoustic token sequence a,thereby learning to predict temporally aligned pitch trajectories from acoustic inputs. Once trained, the SVT module is frozen to serve as a fixed auxiliary supervisor during S2A training.

We then fine-tune the S2A model built upon the MaskGCT framework [18], which leverages masked acoustic modeling 

Algorithm 1 Finetuning S2A with Contrastive Learning and 
SVT Supervision 

Require:S2A model parameters θ;frozen SVT modelfsyr;
training set D; loss weights λCL, λsvT, λmask;  number of 
epochs N; learning rate η

Ensure: Trained parameters θ

1: for i = 1 to N do 

2:Sample batch B = {x1, . . .,xK}from D 
3:=
{xKg+1, . . .,XK}

4:
5:
6:a←PromptGen(B), a←PromptGen(B′)
7:B←B∪a,B′←B′∪a 
8:Forward pass:
9:e ← f s2A(B), e′ ←f S2A(B′)

10:Split e into ga = e1: and a = eg+1:K 
11:Split einto gb = 1:and b = ()Kg+1:K 
12:ga←AvgPool(ga), gb←AvgPool(gb)
13:Contrastive losses:
14:Compute LscL from ga and g according to (3)
15:Compute LfCL from fa and b according to (5)
16:Compute LCL according to (6)

17:Mask prediction and SVT loss:
18:a←fhead(fa)

19:Lmask← MaskLoss(a, a)

20:mp ← fsvT(StopGrad(a))

21:Compute LsvT from mp and mp according to (9)
22:Total loss and update:
23:L ← λCL · LCL + λSvT · LSvT + λmask· Lmask 
24:θ←θ−·∇θL 

25: end for 

for non-autoregressive generation. The training objective for the S2A model comprises three components: (1) the mask token prediction loss $\mathcal{L}_{\mathrm{m a s k}}$, which reconstructs randomly masked acoustic tokens from noisy inputs using a masked denoising objective; (2) a coarse-to-fine contrastive loss$\mathcal{L}_{\mathrm{C L}}$。,composed of sequence-level$(\mathcal{L}_{\mathrm{S C L}})$and frame-level$(\mathcal{L}_{\mathrm{F C L}})$)terms, to enforce consistency between the melody condition and generated acoustic tokens while mitigating prosody leakage from the prompt; and (3) an auxiliary SVT loss$\mathcal{L}_{\mathrm{S V T}}$,which encourages the predicted acoustic tokens to be rhythmically and melodically consistent with the SVT-inferred pitch contour. The fine-tuning algorithm for the S2A model is summarized in Algorithm 1. Each training sample$\mathbf{x}_{k}\:\in\:\mathcal{B}$comprises a semantic sequence$\mathbf{s}_{k}$,a regulated pitch sequence$\tilde{\mathbf{m}}_{k}^{p}$, and a time-aligned acoustic token sequence$\mathbf{a}_{k,t}$ 

To improve adaptation efficiency and reduce overfitting, we apply Low-Rank Adaptation (LoRA) [64] to fine-tune the S2A model's diffusion estimator module, which is implemented using a DiffLlama-style architecture. LoRA introduces trainable low-rank matrices into the linear layers of pretrained models,enabling efficient fine-tuning by updating only a small subset of parameters while keeping the original weights frozen. This allows our model to retain prior knowledge from the TTS
