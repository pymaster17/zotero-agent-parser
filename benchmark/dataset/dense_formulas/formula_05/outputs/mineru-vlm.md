target acoustic token sequence. In this setting, $c_{cap}$ is instantiated from speaker-level captions.

Accordingly, the base training objective of the dialogue branch is

$$
L _ {\mathrm{dialogue}} ^ {\mathrm{base}} = 2 \big ((1 - \alpha) L _ {c 0} + \alpha L _ {\mathrm{dec}} \big) + 0. 0 1 L _ {\mathrm{txt}} + 2. 0 L _ {\mathrm{cot}}.\tag{5}
$$

Here, $L_{c0}$ and $L_{dec}$ are defined in the same way as in the single-utterance branch, $L_{txt}$ denotes the cross-entropy loss on the supervised target text tokens, and $L_{cot}$ denotes the cross-entropy loss on the CoT tokens.

Overall Objective. For both settings, the hierarchical variational timbre conditioning module introduces latent prediction losses and KL regularization terms. The final training objective is

$$
{\cal L} = {\cal L} _ {\mathrm{base}} + \lambda_ {\mathrm{spk}} {\cal L} _ {\mathrm{spk-lat}} + \lambda_ {\mathrm{rec}} {\cal L} _ {\mathrm{rec}} + \lambda_ {\mathrm{KL}} ^ {z _ {2}} {\cal L} _ {\mathrm{KL}} ^ {z _ {2}} + \lambda_ {\mathrm{KL}} ^ {z _ {1}} {\cal L} _ {\mathrm{KL}} ^ {z _ {1}},\tag{6}
$$

where $L_{base}$ denotes either $L_{single}^{base}$ or $L_{dialogue}^{base}$ depending on the training branch, $L_{spk-lat}$ denotes the latent prediction loss for $e_{spk}$ , $L_{rec}$ denotes the latent reconstruction loss for $z_{2}$ and $z_{1}$ , $L_{KL}^{z_{2}}$ and $L_{KL}^{z_{1}}$ denote the KL regularization terms for $z_{2}$ and $z_{1}$ , where $z_{2}$ and $z_{1}$ are hierarchical variational timbre conditioning module posteriors, and $\lambda_{spk}$ , $\lambda_{rec}$ , $\lambda_{KL}^{z_{2}}$ , and $\lambda_{KL}^{z_{1}}$ are scalar loss weights.

## 3.3 Factorized Hierarchical Variational Timbre Conditioning

To reduce the entanglement between stable timbre and utterance-specific expression in reference speech, we introduce a hierarchical variational conditioning module inspired by the core factorization idea of FHVAE. Our design is based on two temporal assumptions. First, within a full utterance, speaker timbre and voice attributes such as gender, age, and vocal texture remain approximately constant, whereas emotion and tone may vary over time. Second, within a short segment, emotion and tone can be treated as locally stationary. Under these assumptions, a pooled full-utterance representation preserves stable speaker factors while smoothing time-varying affective factors, whereas a pooled segment representation retains the same stable speaker factors together with a segment-local snapshot of emotion and tone.

Accordingly, we use two granularities of latent conditioning. A speaker encoder with global temporal pooling extracts an utterance-level speaker embedding $e_{spk}$ from the full reference utterance. In parallel, short segments are encoded into a pooled latent $z_{2}$ and a frame-level latent $z_{1}$ . Because $z_{2}$ is obtained from pooled segment representations, it tends to capture factors that are locally constant within the segment, including timbre, speaker attributes, and the local affective state. By contrast, $z_{1}$ captures finer-grained frame-level variation such as phonetic content and prosody. The key idea is then to regularize the segment posterior $q(z_{2} \mid s)$ toward an utterance-conditioned prior $p(z_{2} \mid e_{\mathrm{spk}})$ . Since $e_{spk}$ and $z_{2}$ share stable speaker information but do not represent emotion and tone at the same temporal granularity, this KL regularization encourages the shared stable component to be preserved while attenuating segment-specific affective variation in $z_{2}$ .

Let $S(a^{\mathrm{ref}}) = \{s^{(m)}\}_{m=1}^{M}$ denote the set of short segments extracted from a reference speech sample $a^{\mathrm{ref}}$ . We first extract the utterance-level speaker embedding from the full utterance:

$$
e _ {\mathrm{spk}} = \text { SpeakerEnc } (a ^ {\mathrm{ref}}),\tag{7}
$$

where SpeakerEnc( $\cdot$ ) denotes a speaker encoder with global temporal pooling.

For notational simplicity, we write the hierarchical posterior for a generic segment $s \in \mathcal{S}(a^{\mathrm{ref}})$ and average the corresponding losses over all segments from the same reference utterance. The hierarchical posterior is

$$
q _ {\phi} (z _ {1}, z _ {2} \mid s) = q _ {\phi_ {2}} (z _ {2} \mid s) \cdot q _ {\phi_ {1}} (z _ {1} \mid s, z _ {2}),\tag{8}
$$

where $q_{\phi_{2}}(z_{2} \mid s)$ is the posterior of the pooled segment latent and $q_{\phi_{1}}(z_{1} \mid s, z_{2})$ is the posterior of the frame-level latent conditioned on both the segment and $z_{2}$ . Here, $z_{2} \in R^{d_{2}}$ denotes the pooled segment latent, and $z_{1}$ denotes the frame-level latent used in the acoustic generation pathway. Their Gaussian posteriors are defined as

$$
q _ {\phi_ {2}} (z _ {2} \mid s) = \mathcal {N} \big (g _ {\mu_ {z _ {2}}} (s), \mathrm{diag} (g _ {\sigma_ {z _ {2}}} ^ {2} (s)) \big),\tag{9}
$$

$$
q _ {\phi_ {1}} (z _ {1} \mid s, z _ {2}) = \mathcal {N} \big (g _ {\mu_ {z _ {1}}} (s, z _ {2}), \operatorname{diag} (g _ {\sigma_ {z _ {1}}} ^ {2} (s, z _ {2})) \big),\tag{10}
$$

where $g_{\mu_{z_{2}}}(\cdot)$ and $g_{\sigma_{z_{2}}}(\cdot)$ are the mean and scale predictors for $z_{2}$ , and $g_{\mu_{z_{1}}}(\cdot,\cdot)$ and $g_{\sigma_{z_{1}}}(\cdot,\cdot)$ are the mean and scale predictors for $z_{1}$ .

We use a standard normal prior for $z_{1}$ and an utterance-conditioned prior for $z_{2}$ :

$$
\mu_ {\mathrm{spk}} = f _ {\eta} (e _ {\mathrm{spk}}),\tag{11}
$$

$$
p (z _ {2} \mid e _ {\mathrm{spk}}) = \mathcal {N} (\mu_ {\mathrm{spk}}, I), \qquad p (z _ {1}) = \mathcal {N} (0, I),\tag{12}
$$

where $f_{\eta}(\cdot)$ projects the utterance-level speaker embedding to the mean of the prior distribution for $z_{2}$ , and I is the identity covariance matrix.

The corresponding KL regularizers are

$$
L _ {\mathrm{KL}} ^ {z _ {2}} = \frac {1}{M} \sum_ {m = 1} ^ {M} D _ {\mathrm{KL}} \Big (q _ {\phi_ {2}} (z _ {2} \mid s ^ {(m)}) \| p (z _ {2} \mid e _ {\mathrm{spk}}) \Big),\tag{13}
$$

$$
L _ {\mathrm{KL}} ^ {z _ {1}} = \frac {1}{M} \sum_ {m = 1} ^ {M} D _ {\mathrm{KL}} \left(q _ {\phi_ {1}} (z _ {1} \mid s ^ {(m)}, z _ {2}) \| \mathcal {N} (0, I)\right).\tag{14}
$$

The term $L_{KL}^{22}$ encourages the pooled segment latent $z_{2}$ to remain close to the utterance-level speaker representation whenever the two agree, thereby reinforcing stable timbre-related information while discouraging segment-specific variation that is not consistent across the full utterance.

To enable inference without reference speech, we further predict the utterance-level from textual conditions:

$$
\hat {e} _ {\mathrm{spk}} = f _ {\psi} (h _ {\mathrm{cap}}),\tag{15}
$$

where $f_{\psi}(\cdot)$ is prediction head, $h_{cap}$ denotes the last hidden states of the caption segment. We align them with the corresponding training-time representations by

$$
L _ {\mathrm{spk-lat}} = \left\| \hat {e} _ {\mathrm{spk}} - \mathrm{sg} (e _ {\mathrm{spk}}) \right\| _ {2} ^ {2},\tag{16}
$$

where $\operatorname{sg}(\cdot)$ denotes the stop-gradient operator and $\|\cdot\|_{2}^{2}$ denotes the squared Euclidean distance.

At training time, $e_{spk}$ is injected into the backbone Transformer as a stable timbre condition. At inference time, the model supports both caption-guided generation, where $\hat{e}_{spk}$ is predicted from textual conditions, and timbre-reuse generation, where a previously obtained $e_{spk}$ is fixed to preserve the designed timbre.