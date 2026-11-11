## Appendix

## A Proof of theorem 1

For completeness, we first restate the theorem with the precise bounds derived from the assumptions.

Theorem 1 (Logit-wise Effect of LM-Aligned Target v.s. Reconstruction Target (Restated)). Under the specified setting and assumptions, for a learning rate $\lambda_{lr} > 0$ , the expected change in logits $\Delta\ell_{n}$ after one update step using the NTP-aligned target satisfies:

$$
\text {(Correct logit increases)} \quad \mathbb {E} \left[ \Delta \ell_ {n} [ v ^ {*} ] \right] \geq \lambda_ {l r} \cdot c _ {n o r m} ^ {2} \cdot c _ {a l i g n},\tag{4}
$$

$$
\text {(Other logits almost unchanged)} \quad | \mathbb {E} [ \Delta \ell_ {n} [ w ] ] | \leq \lambda_ {l r} \cdot \epsilon \cdot c _ {\text {align}}, \quad \forall w \neq v ^ {*}.\tag{5}
$$

In contrast, for the reconstruction target, the expected change in logits is negligible for the correct token:

$$
\left| \mathbb {E} \left[ \Delta \ell_ {n} [ v ^ {*} ] \right] \right| \leq \lambda_ {l r} \cdot \epsilon \cdot c _ {a l i g n}.\tag{6}
$$

Proof. We begin from the setup defined in section 3.3. The change to the fast weights $W_{down}$ from all prior context tokens is given by $\Delta W_{down} = \lambda_{lr} \sum_{t \in prior} v_t z_t^\top$ , where we use $\lambda_{lr}$ to denote the learning rate $\eta$ for consistency with the theorem statement. The resulting change in the logit for an arbitrary token w at the query position n is:

$$
\Delta \pmb {\ell} _ {n} [ w ] = \mathbf {e} _ {w} ^ {\top} (\Delta \mathbf {W} _ {\mathrm{down}}) \mathbf {z} _ {n} = \lambda_ {\mathrm{lr}} \sum_ {t \in \mathrm{prior}} \mathbf {e} _ {w} ^ {\top} (\mathbf {v} _ {t} \mathbf {z} _ {t} ^ {\top}) \mathbf {z} _ {n}.\tag{7}
$$

Since $e_{w}^{\top}v_{t}$ and $z_{t}^{\top}z_{n}$ are scalars, we can rearrange the terms to get:

$$
\Delta \boldsymbol {\ell} _ {n} [ w ] = \lambda_ {\mathrm{lr}} \sum_ {t \in \mathrm{prior}} (\mathbf {e} _ {w} ^ {\top} \mathbf {v} _ {t}) (\mathbf {z} _ {t} ^ {\top} \mathbf {z} _ {n}).\tag{8}
$$

To analyze the expected change, we take the expectation over the representations. Applying the linearity of expectation, we have:

$$
\mathbb {E} [ \Delta \pmb {\ell} _ {n} [ w ] ] = \lambda_ {\mathrm{lr}} \sum_ {t \in \mathrm{prior}} \mathbb {E} [ (\mathbf {e} _ {w} ^ {\top} \mathbf {v} _ {t}) (\mathbf {z} _ {t} ^ {\top} \mathbf {z} _ {n}) ].\tag{9}
$$

Per our setup, the target vectors $v_{t}$ (e.g., $e_{x_{t}}$ or $e_{x_{t+1}}$ ) are treated as determined. Thus, we can factor them out of the expectation:

$$
\mathbb {E} [ \Delta \boldsymbol {\ell} _ {n} [ w ] ] = \lambda_ {\mathrm{lr}} \sum_ {t \in \mathrm{prior}} \mathbf {e} _ {w} ^ {\top} \mathbb {E} [ \mathbf {v} _ {t} \mathbf {z} _ {t} ^ {\top} \mathbf {z} _ {n} ].\tag{10}
$$

Now, we invoke Assumption 2. It states that for the unique key position $t^*$ , we have $\mathbb{E}[\mathbf{z}_{t^*}^\top \mathbf{z}_n] = c_{\mathrm{align}}$ , and for all other prior positions $t \neq t^*$ , the updates provide no information gain, which implies $\mathbb{E}[\mathbf{v}_t\mathbf{z}_t^\top \mathbf{z}_n] = \mathbf{0}$ . This simplifies the summation to a single term corresponding to the key-value pair $(k^{*}, v^{*})$ at position $t^*$ :

$$
\mathbb {E} \left[ \Delta \pmb {\ell} _ {n} [ w ] \right] = \lambda_ {\mathrm{lr}} \cdot \mathbb {E} \left[ (\mathbf {e} _ {w} ^ {\top} \mathbf {v} _ {t ^ {*}}) \cdot (\mathbf {z} _ {t ^ {*}} ^ {\top} \mathbf {z} _ {n}) \right].\tag{11}
$$

We now analyze this simplified expression for the two target choices.

## Case 1: NTP-Aligned Target ( $v_{t^{*}} = e_{x_{t^{*}+1}}$ )

First, we consider the logit of the correct token, $w = v^{*}$ . Substituting the target and the token into equation (11) yields:

$$
\mathbb {E} \left[ \Delta \boldsymbol {\ell} _ {n} [ v ^ {*} ] \right] = \lambda_ {\mathrm{lr}} \cdot \mathbb {E} \left[ \left(\mathbf {e} _ {v ^ {*}} ^ {\top} \mathbf {e} _ {v ^ {*}}\right) \cdot \left(\mathbf {z} _ {t ^ {*}} ^ {\top} \mathbf {z} _ {n}\right) \right].\tag{12}
$$

By Assumption 1, token embeddings have a non-trivial magnitude, $\|e_{v^{*}}\|^{2} \geq c_{norm}^{2}$ . This gives us the lower bound in equation (4):

$$
\mathbb {E} \left[ \Delta \pmb {\ell} _ {n} [ v ^ {*} ] \right] \geq \lambda_ {\mathrm{lr}} \cdot c _ {\mathrm{align}} \cdot c _ {\mathrm{norm}} ^ {2}.\tag{13}
$$