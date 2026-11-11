target acoustic token sequence. In this setting,  $c_{cap}$ is instantiated from speaker-level captions.

Accordingly, the base training objective of the dialogue branch is

$$
L_{dialogue}^{base}=2\Big((1-\alpha)L_{c0}+\alpha L_{dec}\Big)+0.01L_{txt}+2.0L_{cot}.
$$

Here,  $L_{c0}$ and  $L_{dec}$ are defined in the same way as in the single-utterance branch,  $L_{txt}$ denotes the cross-entropy loss on the supervised target text tokens, and  $L_{cot}$ denotes the cross-entropy loss on the CoT tokens.

Overall Objective. For both settings, the hierarchical variational timbre conditioning module introduces latent prediction losses and KL regularization terms. The final training objective is

$$
L=L_{base}+\lambda_{spk}L_{spk-lat}+\lambda_{rec}L_{rec}+\lambda_{KL}^{z_{2}}L_{KL}^{z_{2}}+\lambda_{KL}^{z_{1}}L_{KL}^{z_{1}},
$$

where  $L_{\text{base}}$ denotes either  $L_{\text{single}}^{\text{base}}$ or  $L_{\text{dialogue}}^{\text{base}}$ depending on the training branch,  $L_{\text{spk-lat}}$ denotes the latent prediction loss for  $e_{\text{spk}}$,  $L_{\text{rec}}$ denotes the latent reconstruction loss for  $z_2$ and  $z_1$,  $L_{\text{KL}}^{\text{z}_2}$ and  $L_{\text{KL}}^{\text{z}_1}$ denote the KL regularization terms for  $z_2$ and  $z_1$, where  $z_2$ and  $z_1$ are hierarchical variational timbre conditioning module posteriors, and  $\lambda_{\text{spk}}$,  $\lambda_{\text{rec}}$,  $\lambda_{\text{KL}}^2$, and  $\lambda_{\text{KL}}^{\text{z}_1}$ are scalar loss weights.

### 3.3 Factorized Hierarchical Variational Timbre Conditioning

To reduce the entanglement between stable timbre and utterance-specific expression in reference speech, we introduce a hierarchical variational conditioning module inspired by the core factorization idea of FHVAE. Our design is based on two temporal assumptions. First, within a full utterance, speaker timbre and voice attributes such as gender, age, and vocal texture remain approximately constant, whereas emotion and tone may vary over time. Second, within a short segment, emotion and tone can be treated as locally stationary. Under these assumptions, a pooled full-utterance representation preserves stable speaker factors while smoothing time-varying affective factors, whereas a pooled segment representation retains the same stable speaker factors together with a segment-local snapshot of emotion and tone.

Accordingly, we use two granularities of latent conditioning. A speaker encoder with global temporal pooling extracts an utterance-level speaker embedding  $e_{spk}$ from the full reference utterance. In parallel, short segments are encoded into a pooled latent  $z_{2}$ and a frame-level latent  $z_{1}$. Because  $z_{2}$ is obtained from pooled segment representations, it tends to capture factors that are locally constant within the segment, including timbre, speaker attributes, and the local affective state. By contrast,  $z_{1}$ captures finer-grained frame-level variation such as phonetic content and prosody. The key idea is then to regularize the segment posterior  $q(z_{2} \mid s)$ toward an utterance-conditioned prior  $p(z_{2} \mid e_{spk})$. Since  $e_{spk}$ and  $z_{2}$ share stable speaker information but do not represent emotion and tone at the same temporal granularity, this KL regularization encourages the shared stable component to be preserved while attenuating segment-specific affective variation in  $z_{2}$.

Let  $S(a^{\text{ref}}) = \{s^{(m)}\}_{m=1}^M$ denote the set of short segments extracted from a reference speech sample  $a^{\text{ref}}$. We first extract the utterance-level speaker embedding from the full utterance:

$$
e_{\mathrm{s p k}}=\mathrm{S p e a k e r E n c}(a^{\mathrm{r e f}}),
$$

where SpeakerEnc( $\cdot$) denotes a speaker encoder with global temporal pooling.

For notational simplicity, we write the hierarchical posterior for a generic segment  $s \in \mathcal{S}(a^{\mathrm{ref}})$ and average the corresponding losses over all segments from the same reference utterance. The hierarchical posterior is

$$
q_{\phi}(z_{1},z_{2}\mid s)=q_{\phi_{2}}(z_{2}\mid s)\cdot q_{\phi_{1}}(z_{1}\mid s,z_{2}),
$$

where  $q_{\phi_2}(z_2 \mid s)$ is the posterior of the pooled segment latent and  $q_{\phi_1}(z_1 \mid s, z_2)$ is the posterior of the frame-level latent conditioned on both the segment and  $z_2$. Here,  $z_2 \in \mathbb{R}^{d_2}$ denotes the pooled segment latent, and  $z_1$ denotes the frame-level latent used in the acoustic generation pathway. Their Gaussian posteriors are defined as

$$
q_{\phi_{2}}(z_{2}\mid s)=\mathcal{N}\big(g_{\mu_{z_{2}}}(s),\mathrm{d i a g}(g_{\sigma_{z_{2}}}^{2}(s))\big),
$$

$$
q_{\phi_{1}}(z_{1}\mid s,z_{2})={\mathcal{N}}\big(g_{\mu_{z_{1}}}(s,z_{2}),\mathrm{d i a g}(g_{\sigma_{z_{1}}}^{2}(s,z_{2}))\big),
$$

where  $g_{\mu z_2}(\cdot)$ and  $g_{\sigma z_2}(\cdot)$ are the mean and scale predictors for  $z_2$, and  $g_{\mu z_1}(\cdot, \cdot)$ and  $g_{\sigma z_1}(\cdot, \cdot)$ are the mean and scale predictors for  $z_1$.

We use a standard normal prior for  $z_{1}$ and an utterance-conditioned prior for  $z_{2}$:

$$
\mu_{\mathrm{s p k}}=f_{\eta}(e_{\mathrm{s p k}}),
$$

$$
p(z_{2}\mid e_{\mathrm{s p k}})=N(\mu_{\mathrm{s p k}},I),\qquad p(z_{1})=N(0,I),
$$

where  $f_{\eta}(\cdot)$ projects the utterance-level speaker embedding to the mean of the prior distribution for  $z_{2}$, and I is the identity covariance matrix.

The corresponding KL regularizers are

$$
L_{\mathrm{K L}}^{z_{2}}=\frac{1}{M}\sum_{m=1}^{M}D_{\mathrm{K L}}\Big(q_{\phi_{2}}(z_{2}\mid s^{(m)})\parallel p(z_{2}\mid e_{\mathrm{s p k}})\Big),
$$

$$
L_{\mathrm{K L}}^{z_{1}}=\frac{1}{M}\sum_{m=1}^{M}D_{\mathrm{K L}}\Big(q_{\phi_{1}}\left(z_{1}\mid s^{(m)},z_{2}\right)\parallel\mathcal{N}(0,I)\Big).
$$

The term  $L_{\mathrm{KL}}^{z_2}$ encourages the pooled segment latent  $z_2$ to remain close to the utterance-level speaker representation whenever the two agree, thereby reinforcing stable timbre-related information while discouraging segment-specific variation that is not consistent across the full utterance.

To enable inference without reference speech, we further predict the utterance-level from textual conditions:

$$
\hat{e}_{\mathrm{s p k}}=f_{\psi}(h_{\mathrm{c a p}}),
$$

where  $f_{\psi}(\cdot)$ is prediction head,  $h_{\mathrm{cap}}$ denotes the last hidden states of the caption segment. We align them with the corresponding training-time representations by

$$
L_{\mathrm{s p k-l a t}}=\left\|\hat{e}_{\mathrm{s p k}}-\mathrm{s g}(e_{\mathrm{s p k}})\right\|_{2}^{2},
$$

where  $sg(\cdot)$ denotes the stop-gradient operator and  $\|\cdot\|_{2}^{2}$ denotes the squared Euclidean distance.

At training time,  $e_{spk}$ is injected into the backbone Transformer as a stable timbre condition. At inference time, the model supports both caption-guided generation, where  $\hat{e}_{spk}$ is predicted from textual conditions, and timbre-reuse generation, where a previously obtained  $e_{spk}$ is fixed to preserve the designed timbre.
