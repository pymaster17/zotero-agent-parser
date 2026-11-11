## Appendix 

## A Proof of theorem 1

For completeness, we first restate the theorem with the precise bounds derived from the assumptions.

Theorem 1 (Logit-wise Effect of LM-Aligned Target v.s. Reconstruction Target (Restated)). Under the specified setting and assumptions, for a learning rate $\lambda_{\mathit{l r}}>0$, the expected change in logits$\Delta\ell_{n}$ after one update step usinq the NTP-aligned target satisfies:

$$
\begin{aligned}{\mathsf{\small{\begin{array}{c}{\mathsf{\small{\begin{array}{c}{\mathsf{\small{\ell}}C o r r e c t l o g i t i n c r e a s e s}}\\ \end{array}}}\\ \end{array}}}}&{{}\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]\geq\lambda_{\mathit{\small{\begin{array}{c}{\small{\small{l r}}}\\ \end{array}}}}\cdot c_{\mathit{\small{\begin{array}{c}{\small{\small{n o r m}}}\\ \end{array}}}}^{2}\cdot c_{\mathit{\small{\begin{array}{c}{\small{\small{a l i g n}}}\\ \end{array}}}}}\\ {\mathsf{\small{\begin{array}{c}{\mathsf{\small{\small{\ell}}C o r r e c t l o g i t s c}}\\ \end{array}}}}&{{}\left|\mathbb{E}\left[\Delta\ell_{n}[w]\right]\right|\leq\lambda_{\mathit{\small{\small{l r}}}}\cdot\epsilon\cdot c_{\mathit{\small{\small{a l i g n}}}},\quad\forall w\neq v^{*}.}\\ \end{aligned}
$$

In contrast, for the reconstruction target,the expected change in logits is negligible for the correct token:

$$
|\mathbb{E}\left[\Delta\mathbf{\ell}_{n}[v^{*}]\right]|\leq\lambda_{\mathit{l r}}\cdot\epsilon\cdot c_{\mathit{a l i g n}}.
$$

Proof. We begin from the setup defined in section 3.3. The change to the fast weights $\mathbf{W}_{\mathrm{d o w n}}$from all prior context tokens is given by$\begin{array}{r}{\Delta\mathbf{W}_{\mathrm{d o w n}}=\lambda_{\mathrm{l r}}\sum_{t\in\mathrm{p r i o r}}\mathbf{v}_{t}\mathbf{z}_{t}^{\top}}\end{array}$, where we use$\lambda_{\mathrm{l r}}$ to denote the learning rate η for consistency with the theorem statement. The resulting change in the logit for an arbitrary token w at the query position n is:

$$
\Delta\mathbf{\ell}_{n}[w]=\mathbf{e}_{w}^{\top}(\Delta\mathbf{W}_{\operatorname{d o w n}})\mathbf{z}_{n}=\lambda_{\operatorname{l r}}\sum_{t\in\operatorname{p r i o r}}\mathbf{e}_{w}^{\top}(\mathbf{v}_{t}\mathbf{z}_{t}^{\top})\mathbf{z}_{n}.
$$

Since $\mathbf{e}_{w}^{\top}\mathbf{v}_{t}$and$\mathbf{z}_{t}^{\top}\mathbf{z}_{n}$ are scalars, we can rearrange the terms to get:

$$
\Delta\mathbf{\ell}_{n}[w]=\lambda_{\operatorname{l r}}\sum_{t\in\operatorname{p r i o r}}(\mathbf{e}_{w}^{\top}\mathbf{v}_{t})(\mathbf{z}_{t}^{\top}\mathbf{z}_{n}).
$$

To analyze the expected change, we take the expectation over the representations. Applying the linearity of expectation, we have:

$$
\mathbb{E}[\Delta\mathbf{\ell}_{n}[w]]=\lambda_{\operatorname{l r}}\sum_{t\in\operatorname{p r i o r}}\mathbb{E}[(\mathbf{e}_{w}^{\top}\mathbf{v}_{t})(\mathbf{z}_{t}^{\top}\mathbf{z}_{n})].
$$

Per our setup, the target vectors $\mathbf{v}_{t}(\mathrm{e.g.,}\mathbf{e}_{x_{t}}\mathrm{o r}\mathbf{e}_{x_{t+1}})$ are treated as determined. Thus, we can factor them out of the expectation:

$$
\mathbb{E}[\Delta\mathbf{\ell}_{n}[w]]=\lambda_{\operatorname{l r}}\sum_{t\in\operatorname{p r i o r}}\mathbf{e}_{w}^{\top}\mathbb{E}[\mathbf{v}_{t}\mathbf{z}_{t}^{\top}\mathbf{z}_{n}].
$$

Now, we invoke Assumption 2. It states that for the unique key position $t^{*}$, we have$\mathbb{E}[\mathbf{z}_{t^{*}}^{\top}\mathbf{z}_{n}]=c_{\mathrm{a l i g n}}$,and for all other prior positions$t\neq t^{*}$, the updates provide no information gain, which impllies$\mathbb{E}[\mathbf{v}_{t}\mathbf{z}_{t}^{\top}\mathbf{z}_{n}]=\mathbf{0}$. This simplifies the summation to a single term corresponding to the key-value pair$(k^{*},v^{*})$at position$t^{*}$ :

$$
\mathbb{E}\left[\Delta\mathbf{\ell}_{n}[w]\right]=\lambda_{\operatorname{l r}}\cdot\mathbb{E}\left[(\mathbf{e}_{w}^{\top}\mathbf{v}_{t^{*}})\cdot(\mathbf{z}_{t^{*}}^{\top}\mathbf{z}_{n})\right].
$$

We now analyze this simplified expression for the two target choices.

## Case 1: NTP-Aligned Target $\{\mathbf{v}_{t^{*}}=\mathbf{e}_{x_{t^{*}+1}}\}$ 

First, we consider the logit of the correct tokn,$w=v^{*}$ . Substituting the target and the token into equation (11) yields:

$$
\mathbb{E}\left[\Delta\mathbf{\ell}_{n}[v^{*}]\right]=\lambda_{\operatorname{l r}}\cdot\mathbb{E}\left[(\mathbf{e}_{v^{*}}^{\top}\mathbf{e}_{v^{*}})\cdot(\mathbf{z}_{t^{*}}^{\top}\mathbf{z}_{n})\right].
$$

By Assumption 1, token embeddings have a non-trivial magnitude,$\|\mathbf{e}_{v^{*}}\|^{2}\geq c_{\mathrm{n o r m}}^{2}$ . This gives us the lower bound in equation (4):

$$
\mathbb{E}\left[\Delta\ell_{n}[v^{*}]\right]\geq\lambda_{\operatorname{l r}}\cdot c_{\operatorname{a l i g n}}\cdot c_{\operatorname{n o r m}}^{2}.
$$
