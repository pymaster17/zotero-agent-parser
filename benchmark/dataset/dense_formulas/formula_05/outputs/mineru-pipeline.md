target acoustic token sequence. In this setting, $c _ { \mathrm { c a p } }$ is instantiated from speaker-level captions.

Accordingly, the base training objective of the dialogue branch is

$$
L _ { \mathrm { d i a l o g u e } } ^ { \mathrm { b a s e } } = 2 \big ( ( 1 - \alpha ) L _ { c 0 } + \alpha L _ { \mathrm { d e c } } \big ) + 0 . 0 1 L _ { \mathrm { t x t } } + 2 . 0 L _ { \mathrm { c o t } } .\tag{5}
$$

Here, $L _ { c 0 }$ and $L _ { \mathrm { d e c } }$ are defined in the same way as in the singleutterance branch, $L _ { \mathrm { t x t } }$ denotes the cross-entropy loss on the supervised target text tokens, and $L _ { \mathrm { c o t } }$ denotes the cross-entropy loss on the CoT tokens.

Overall Objective. For both settings, the hierarchical variational timbre conditioning module introduces latent prediction losses and KL regularization terms. The final training objective is

$$
L = L _ { \mathrm { b a s e } } + \lambda _ { \mathrm { s p k } } L _ { \mathrm { s p k - l a t } } + \lambda _ { \mathrm { r e c } } L _ { \mathrm { r e c } } + \lambda _ { \mathrm { K L } } ^ { z _ { 2 } } L _ { \mathrm { K L } } ^ { z _ { 2 } } + \lambda _ { \mathrm { K L } } ^ { z _ { 1 } } L _ { \mathrm { K L } } ^ { z _ { 1 } } ,\tag{6}
$$

where $L _ { \mathrm { b a s e } }$ denotes either $L _ { \mathrm { s i n g l e } } ^ { \mathrm { b a s e } } \ \mathrm { o r } L _ { \mathrm { d i a l o g u e } } ^ { \mathrm { b a s e } }$ depending on the training branch, $L _ { \mathrm { s p k - l a t } }$ denotes the latent prediction loss for $e _ { \mathrm { s p k } } , L _ { \mathrm { r e c } }$ denotes the latent reconstruction loss for $z _ { 2 }$ and $z _ { 1 } , L _ { \mathrm { K L } } ^ { z _ { 2 } }$ and $L _ { \mathrm { K L } } ^ { z _ { 1 } }$ denote the KL regularization terms for $z _ { 2 }$ and $z _ { 1 } ,$ where $z _ { 2 }$ and $z _ { 1 }$ are hierarchical variational timbre conditioning module posteriors, and $\lambda _ { \mathrm { s p k } } , \lambda _ { \mathrm { r e c } } , \lambda _ { \mathrm { K L } } ^ { z _ { 2 } }$ , and $\lambda _ { \mathrm { K L } } ^ { z _ { 1 } }$ are scalar loss weights.

## 3.3 Factorized Hierarchical Variational Timbre Conditioning

To reduce the entanglement between stable timbre and utterancespecific expression in reference speech, we introduce a hierarchical variational conditioning module inspired by the core factorization idea of FHVAE. Our design is based on two temporal assumptions. First, within a full utterance, speaker timbre and voice attributes such as gender, age, and vocal texture remain approximately constant, whereas emotion and tone may vary over time. Second, within a short segment, emotion and tone can be treated as locally stationary. Under these assumptions, a pooled full-utterance representation preserves stable speaker factors while smoothing time-varying affective factors, whereas a pooled segment representation retains the same stable speaker factors together with a segment-local snapshot of emotion and tone.

Accordingly, we use two granularities of latent conditioning. A speaker encoder with global temporal pooling extracts an utterancelevel speaker embedding $e _ { \mathrm { s p k } }$ from the full reference utterance. In parallel, short segments are encoded into a pooled latent $z _ { 2 }$ and a frame-level latent $z _ { 1 } .$ Because $z _ { 2 }$ is obtained from pooled segment representations, it tends to capture factors that are locally constant within the segment, including timbre, speaker attributes, and the local affective state. By contrast, $z _ { 1 }$ captures finer-grained framelevel variation such as phonetic content and prosody. The key idea is then to regularize the segment posterior q(z2 | s) toward an utterance-conditioned prior $p ( z _ { 2 } \mid e _ { \mathrm { s p k } } )$ . Since $e _ { \mathrm { s p k } }$ and $z _ { 2 }$ share stable speaker information but do not represent emotion and tone at the same temporal granularity, this KL regularization encourages the shared stable component to be preserved while attenuating segment-specific affective variation in $z _ { 2 }$

Let $S ( a ^ { \mathrm { r e f } } ) = \{ s ^ { ( m ) } \} _ { m = 1 } ^ { M }$ denote the set of short segments extracted from a reference speech sample $a ^ { \mathrm { r e f } }$ . We first extract the utterance-level speaker embedding from the full utterance:

$$
\begin{array} { r } { e _ { \mathrm { s p k } } = \mathrm { S p e a k e r E n c } ( a ^ { \mathrm { r e f } } ) , } \end{array}\tag{7}
$$

where SpeakerEnc(·) denotes a speaker encoder with global temporal pooling.

For notational simplicity, we write the hierarchical posterior for a generic segment s $\in S ( a ^ { \mathrm { r e f } } )$ and average the corresponding losses over all segments from the same reference utterance. The hierarchical posterior is

$$
q _ { \phi } ( z _ { 1 } , z _ { 2 } \mid s ) = q _ { \phi _ { 2 } } ( z _ { 2 } \mid s ) \cdot q _ { \phi _ { 1 } } ( z _ { 1 } \mid s , z _ { 2 } ) ,\tag{8}
$$

where $q _ { \phi _ { 2 } } ( z _ { 2 } \mid s )$ is the posterior of the pooled segment latent and $q _ { \phi _ { 1 } } ( z _ { 1 } \mid s , z _ { 2 } )$ is the posterior of the frame-level latent conditioned on both the segment and $z _ { 2 } .$ Here, $z _ { 2 } ~ \in ~ \mathbb { R } ^ { d _ { 2 } }$ denotes the pooled segment latent, and $z _ { 1 }$ denotes the frame-level latent used in the acoustic generation pathway. Their Gaussian posteriors are defined as

$$
q _ { \phi _ { 2 } } ( z _ { 2 } \mid s ) = N \bigl ( g _ { \mu _ { z _ { 2 } } } ( s ) , \mathrm { d i a g } ( g _ { \sigma _ { z _ { 2 } } } ^ { 2 } ( s ) ) \bigr ) ,\tag{9}
$$

$$
\begin{array} { r } { q _ { \phi _ { 1 } } ( z _ { 1 } \mid s , z _ { 2 } ) = N \big ( g _ { \mu _ { z _ { 1 } } } ( s , z _ { 2 } ) , \mathrm { ~ d i a g } ( g _ { \sigma _ { z _ { 1 } } } ^ { 2 } ( s , z _ { 2 } ) ) \big ) , } \end{array}\tag{10}
$$

where $g _ { \mu z _ { 2 } } \left( \cdot \right)$ and $g _ { \sigma _ { z _ { 2 } } } ( \cdot )$ are the mean and scale predictors for $z _ { 2 }$ and $g _ { \mu _ { z _ { 1 } } } ( \cdot , \cdot )$ and $g _ { \sigma _ { z _ { 1 } } } ( \cdot , \cdot )$ are the mean and scale predictors for $z _ { 1 }$

We use a standard normal prior for $z _ { 1 }$ and an utterance-conditioned prior for $z _ { 2 } { \mathrm { : } }$

$$
\mu _ { \mathrm { s p k } } = f _ { \eta } ( e _ { \mathrm { s p k } } ) ,\tag{11}
$$

$$
p ( z _ { 2 } \mid e _ { \mathrm { s p k } } ) = N ( \mu _ { \mathrm { s p k } } , I ) , \qquad p ( z _ { 1 } ) = N ( 0 , I ) ,\tag{12}
$$

where $f _ { \eta } ( \cdot )$ projects the utterance-level speaker embedding to the mean of the prior distribution for $z _ { 2 } ,$ and I is the identity covariance matrix.

The corresponding KL regularizers are

$$
{ \cal L } _ { \mathrm { K L } } ^ { z _ { 2 } } = \frac { 1 } { M } \sum _ { m = 1 } ^ { M } D _ { \mathrm { K L } } \Big ( q _ { \phi _ { 2 } } ( z _ { 2 } \mid s ^ { ( m ) } ) \parallel \hat { p } ( z _ { 2 } \mid e _ { \mathrm { s p k } } ) \Big ) ,\tag{13}
$$

$$
L _ { \mathrm { K L } } ^ { z _ { 1 } } = \frac { 1 } { M } \sum _ { m = 1 } ^ { M } D _ { \mathrm { K L } } \left( q _ { \phi _ { 1 } } ( z _ { 1 } \mid s ^ { ( m ) } , z _ { 2 } ) \parallel N ( 0 , I ) \right) .\tag{14}
$$

The term $L _ { \mathrm { K L } } ^ { z _ { 2 } }$ encourages the pooled segment latent $z _ { 2 }$ to remain close to the utterance-level speaker representation whenever the two agree, thereby reinforcing stable timbre-related information while discouraging segment-specific variation that is not consistent across the full utterance.

To enable inference without reference speech, we further predict the utterance-level from textual conditions:

$$
\hat { e } _ { \mathrm { s p k } } = f _ { \psi } ( h _ { \mathrm { c a p } } ) ,\tag{15}
$$

where $f _ { \psi } ( \cdot )$ is prediction head, $h _ { \mathrm { c a p } }$ denotes the last hidden states of the caption segment. We align them with the corresponding training-time representations by

$$
L _ { \mathrm { s p k - l a t } } = \left\| \hat { e } _ { \mathrm { s p k } } - \mathrm { s g } ( e _ { \mathrm { s p k } } ) \right\| _ { 2 } ^ { 2 } ,\tag{16}
$$

where sg(·) denotes the stop-gradient operator and $\| \cdot \| _ { 2 } ^ { 2 }$ denotes the squared Euclidean distance.

At training time, $e _ { \mathrm { s p k } }$ is injected into the backbone Transformer as a stable timbre condition. At inference time, the model supports both caption-guided generation, where $\hat { e } _ { \mathrm { s p k } }$ is predicted from textual conditions, and timbre-reuse generation, where a previously obtained $e _ { \mathrm { s p k } }$ is fixed to preserve the designed timbre.