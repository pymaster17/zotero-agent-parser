## Appendix

## A Proof of theorem 1

For completeness, we first restate the theorem with the precise bounds derived from the assumptions.

Theorem 1 (Logit-wise Effect of LM-Aligned Target v.s. Reconstruction Target (Restated)). Under the specified setting and assumptions, for a learning rate  $\lambda_{lr} > 0$, the expected change in logits  $\Delta\ell_{n}$ after one update step using the NTP-aligned target satisfies:

(Correct logit increases)

$$
\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]\geq\lambda_{l r}\cdot c_{n o r m}^{2}\cdot c_{a l i g n},
$$

(Other logits almost unchanged)

$$
|\mathbb{E}\left[\Delta\ell_{n}[w]\right]|\leq\lambda_{l r}\cdot\epsilon\cdot c_{{a l i g n}},\quad\forall w\neq v^{*}.
$$

In contrast, for the reconstruction target, the expected change in logits is negligible for the correct token:

$$
|\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]|\leq\lambda_{l r}\cdot\epsilon\cdot c_{a l i g n}.
$$

Proof. We begin from the setup defined in section 3.3. The change to the fast weights  $\mathbf{W}_{\text{down}}$ from all prior context tokens is given by  $\Delta \mathbf{W}_{\text{down}} = \lambda_{\text{lr}} \sum_{t \in \text{prior}} \mathbf{v}_t \mathbf{z}_t^\top$, where we use  $\lambda_{\text{lr}}$ to denote the learning rate  $\eta$ for consistency with the theorem statement. The resulting change in the logit for an arbitrary token  $w$ at the query position  $n$ is:

$$
\Delta\ell_{n}[w]=\mathbf{e}_{w}^{\top}(\Delta\mathbf{W}_{\mathrm{d o w n}})\mathbf{z}_{n}=\lambda_{\mathrm{l r}}\sum_{t\in\mathrm{p r i o r}}\mathbf{e}_{w}^{\top}(\mathbf{v}_{t}\mathbf{z}_{t}^{\top})\mathbf{z}_{n}.
$$

Since  $\mathbf{e}_{w}^{\top}\mathbf{v}_{t}$ and  $\mathbf{z}_{t}^{\top}\mathbf{z}_{n}$ are scalars, we can rearrange the terms to get:

$$
\Delta\ell_{n}[w]=\lambda_{\mathrm{l r}}\sum_{t\in\mathrm{p r i o r}}(\mathbf{e}_{w}^{\top}\mathbf{v}_{t})(\mathbf{z}_{t}^{\top}\mathbf{z}_{n}).
$$

To analyze the expected change, we take the expectation over the representations. Applying the linearity of expectation, we have:

$$
\mathbb{E}[\Delta\ell_{n}[w]]=\lambda_{\mathrm{l r}}\sum_{t\in\mathrm{p r i o r}}\mathbb{E}[(\mathbf{e}_{w}^{\top}\mathbf{v}_{t})(\mathbf{z}_{t}^{\top}\mathbf{z}_{n})].
$$

Per our setup, the target vectors  $\mathbf{v}_t$ (e.g.,  $\mathbf{e}_{x_t}$ or  $\mathbf{e}_{x_{t+1}}$) are treated as determined. Thus, we can factor them out of the expectation:

$$
\mathbb{E}[\Delta\ell_{n}[w]]=\lambda_{\operatorname{l r}}\sum_{t\in\operatorname{p r i o r}}\mathbf{e}_{w}^{\top}\mathbb{E}[\mathbf{v}_{t}\mathbf{z}_{t}^{\top}\mathbf{z}_{n}].
$$

Now, we invoke Assumption 2. It states that for the unique key position  $t^{*}$, we have  $\mathbb{E}[\mathbf{z}_{t^{*}}^{\top}\mathbf{z}_{n}] = c_{\text{align}}$, and for all other prior positions  $t \neq t^{*}$, the updates provide no information gain, which implies  $\mathbb{E}[\mathbf{v}_{t}\mathbf{z}_{t}^{\top}\mathbf{z}_{n}] = \mathbf{0}$. This simplifies the summation to a single term corresponding to the key-value pair  $(k^{*}, v^{*})$ at position  $t^{*}$:

$$
\mathbb{E}\left[\Delta\ell_{n}[w]\right]=\lambda_{\mathrm{l r}}\cdot\mathbb{E}\left[\left(\mathbf{e}_{w}^{\top}\mathbf{v}_{t^{*}}\right)\cdot\left(\mathbf{z}_{t^{*}}^{\top}\mathbf{z}_{n}\right)\right].
$$

We now analyze this simplified expression for the two target choices.

## Case 1: NTP-Aligned Target  $(\mathbf{v}_{t^{*}} = \mathbf{e}_{x_{t^{*}+1}})$

First, we consider the logit of the correct token,  $w = v^{*}$. Substituting the target and the token into equation (11) yields:

$$
\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]=\lambda_{\mathrm{l r}}\cdot\mathbb{E}\left[\left(\mathbf{e}_{v^{*}}^{\top}\mathbf{e}_{v^{*}}\right)\cdot\left(\mathbf{z}_{t^{*}}^{\top}\mathbf{z}_{n}\right)\right].
$$

By Assumption 1, token embeddings have a non-trivial magnitude,  $\| \mathbf{e}_v^* \|^2 \geq c_{\text{norm}}^2$. This gives us the lower bound in equation (4):

$$
\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]\geq\lambda_{\mathrm{l r}}\cdot c_{\mathrm{a l i g n}}\cdot c_{\mathrm{n o r m}}^{2}.
$$
