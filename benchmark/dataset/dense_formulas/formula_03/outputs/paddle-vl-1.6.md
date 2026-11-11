### III. THE MODEL

DiaPer shares many facets with other EEND models, such as defining diarization as a per-speaker-per-time-frame binary classification problem. Given a sequence of observations (features)  $\mathbf{X} \in \mathbb{R}^{T \times F}$ where  $T$ denotes the sequence length and  $F$ the feature dimensionality, the model produces  $\mathbf{Y} \in (0, 1)^{T \times S}$ which represent the speech activity probabilities of the  $S$ speakers for each time-frame. Just like with EEND-EDA, the model is trained so that  $\mathbf{Y}$ matches to the reference labels  $\mathbf{Y} \in \{0, 1\}^{T \times S}$ where  $y_{t,s} = 1$ if speaker  $s$ is active at time  $t$ and silent otherwise. The main difference between EEND-EDA and DiaPer is in how the attractors are obtained given the frame embeddings. As shown in Figure 1, DiaPer makes use of Perceivers to obtain the attractors instead of the LSTM-based encoder-decoder.

The main two modules in DiaPer are the frame encoder and the attractor decoder. As shown in Figure 2 and proposed in [13], the frame encoder receives the sequence of frame features  $\mathbf{X}$ and transforms them with a few chained self-attention layers  $\mathbf{E} = \text{FrameEncoder}(\mathbf{X})$ to obtain the frame embeddings  $\mathbf{E} \in \mathbb{R}^{T \times D}$. The attractor decoder receives the frame embeddings and produces attractors  $\mathbf{A} = \text{PercDec}(\mathbf{E})$ with  $\mathbf{A} \in \mathbb{R}^{A \times D^{1}}$ which are in turn compared with the frame embeddings to determine which speaker is active at each timeframe:  $\hat{\mathbf{Y}} = \sigma(\mathbf{E} \text{PercDec}(\mathbf{E})^{\top})$.

In other words, the frame encoder is in charge of transforming the initial input features into deeper and more contextualized representations from which (a) the attractors will be estimated, and (b) the frame-wise activation of each speaker will be determined. Several encoder layers are used to extract such representations and, in a similar way as presented in [27], each layer also includes frame-speaker activities conditioning. As shown in Figure 2, intermediate attractors are calculated given the frame embeddings of each frame encoder layer. The intermediate attractors are then weighted by intermediate frame activities and transformed into the frame embedding space to produce the conditioning. While in EEND-EDA the input frame embeddings are directly processed to obtain attractors, attractors obtained with an attention mechanism need queries to be compatible with keys. The intermediate loss ensures that they match at different encoder layers, thus easing the compatibility at the end of the frame encoder. The attractors are always calculated with the same Perceiver-based decoder, i.e. the parameters are shared for all the intermediate attractors.

More formally, the FrameEncoder consists of

$$
\mathbf{e}_{t}^{(0)}=\mathbf{W}_{i n}\mathbf{x}_{t}+\mathbf{b}_{i n}
$$

$$
\mathbf{E}^{(0)}=[\mathbf{e}_{1}^{(0)},\ldots,\mathbf{e}_{T}^{(0)}]
$$

$$
\mathbf{E}^{(l)}={F r E n c L a y e r}_{l}(\mathbf{E}^{(l-1)}+{C o n d i t i o n}(\mathbf{E}^{(l-1)}))
$$

where  $1 \leq l \leq L$, and  $L$ is the number of self-attention layers ( $FrEncLayer_l$ denoting the  $l^{th}$ self-attention layer) and  $\mathbf{W}_{in} \in \mathbb{R}^{D \times F}$ and  $\mathbf{b}_{in} \in \mathbb{R}^D$ are the weights and biases of the input transformation on the frames.



$$
\bar{\mathbf{E}}^{(l-1)}=L N(\mathbf{E}^{(l-1)})
$$

$$
\hat{\mathbf{E}}^{(l-1)}=L N(\bar{\mathbf{E}}^{(l-1)}+M H S A^{(l)}(\bar{\mathbf{E}}^{(l-1)}))
$$

$$
F F(\hat{\mathbf{E}}^{(l-1)})=R e L U(\hat{\mathbf{E}}^{(l-1)}\mathbf{W}_{1}^{(l)}+\mathbf{1}\mathbf{b}_{1}^{(l)\top})\mathbf{W}_{2}^{(l)}+\mathbf{1}\mathbf{b}_{2}^{(l)\top}
$$

$$
\mathbf{C}_{h}^{(l)}={S o f t m a x}\Big(\frac{\mathbf{\bar{E}}^{(l-1)}\mathbf{Q}_{h}^{(l)}(\mathbf{\bar{E}}^{(l-1)}\mathbf{K}_{h}^{(l)})^{\top}}{\sqrt{d}}\Big)(\mathbf{\bar{E}}^{(l-1)}\mathbf{V}_{h}^{(l)})
$$

$$
\begin{array}{r}{M H S A^{(l)}({\bar{\mathbf{E}}}^{(l-1)})=[{\mathbf{C}}_{1}^{(l)}\ldots{\mathbf{C}}_{H}^{(l)}]\mathbf{O}^{(l)}}\end{array}
$$

$$
FrEncLayer(\mathbf{E}^{(l-1)})=\hat{\mathbf{E}}^{(l-1)}+FF(\hat{\mathbf{E}}^{(l-1)})
$$

where  $H$ is the number of heads (with  $1 \leq h \leq H$),  $\mathbf{W}_1 \in \mathbb{R}^{D \times D_{ff}}$,  $\mathbf{W}_2 \in \mathbb{R}^{D_{ff} \times D}$,  $\mathbf{b}_1 \in \mathbb{R}^{D_{ff}}$,  $\mathbf{b}_2 \in \mathbb{R}^D$ are the weights and biases of the position-wise feed-forward layer,  $1 \in \mathbb{R}^T$ is an all-one vector,  $ReLU(\cdot)$ is the rectified linear unit activation function,  $\mathbf{Q}_h^{(l)} \in \mathbb{R}^{D \times d}$,  $\mathbf{K}_h^{(l)} \in \mathbb{R}^{D \times d}$,  $\mathbf{V}_h^{(l)} \in \mathbb{R}^{D \times d}$,  $\mathbf{O}_h^{(l)} \in \mathbb{R}^{D \times D}$ are the query, key, value and output projection matrices for the  $h^{\text{th}}$ head and  $l^{\text{th}}$ layer, and  $d = \frac{D}{H}$ is the dimension of each head. LN stands for layer normalization, MHSA stands for multi-head self-attention and, FF stands for feed-forward layer.

The conditioning is defined as follows

$$
Condition(\mathbf{E}^{(l-1)})=\hat{\mathbf{Y}}^{(l-1)}PercDec(\mathbf{E}^{(l-1)})\mathbf{W}_{c}
$$

$$
\hat{\mathbf{Y}}^{(l-1)}=\sigma(\mathbf{E}^{(l-1)}{P e r c D e c}(\mathbf{E}^{(l-1)})^{\top}),
$$

where  $PercDec$ is the Perceiver-based attractor decoder,  $\mathbf{W}_c \in \mathbb{R}^{D \times D}$ is a learnable parameter that weights the effect of the intermediate attractors on the frame embeddings. The application of the conditioning mechanism allows the intermediate frame embeddings to be contextualized given the attractors $^2$. We utilize the term “conditioning” to be consistent with [27].

The decoder makes use of a chain of a few Perceiver blocks as depicted in Figure 3. The set of learnable latents is transformed by each block utilizing the frame embeddings as keys and values. The latents are randomly initialized before starting training and learned during that process. Then, they are fixed at inference time and transformed with the successive application of the Perceiver blocks to be adapted for the given recording.

One could have an equal number of latents and attractors, in which case the latents are an initial representation transformed by the blocks to obtain the attractors. In practice, we observed that this leads to instability in the training and that obtaining the attractors as the linear combination of a larger set of (transformed) latents performed better. More formally,
