## Appendix

## A Proof of theorem 1

For completeness, we first restate the theorem with the precise bounds derived from the assumptions.

Theorem 1 (Logit-wise Effect of LM-Aligned Target v.s. Reconstruction Target (Restated)). Under the specified setting and assumptions, for a learning rate $\lambda _ { l r } > 0$ , the expected change in logits $\Delta \ell _ { n }$ after one update step using theNTP-aligned target satisfies:

$$
\begin{array} { r l } { ( \mathsf { C o r r e c t \mathsf { l o g i t i n c r e a s e s } } ) } & { { } \mathbb { E } \left[ \Delta \ell _ { n } \big [ v ^ { * } \big ] \right] \ge \lambda _ { l r } \cdot c _ { n o r m } ^ { 2 } \cdot c _ { a l i g n } , } \end{array}\tag{4}
$$

$$
\begin{array} { r } { ( \mathrm { O t h e r ~ l o g i t s ~ a l m o s t ~ u n c h a n g e d } ) \quad \left| \mathbb { E } \left[ \Delta \ell _ { n } [ w ] \right] \right| \leq \lambda _ { l r } \cdot \epsilon \cdot c _ { a l i g n } , \quad \forall w \neq v ^ { * } . } \end{array}\tag{5}
$$

In contrast, for the reconstruction target, the expected change in logits is negligible for the correct token:

$$
\begin{array} { r } { | \mathbb { E } \left[ \Delta \ell _ { n } [ v ^ { * } ] \right] | \leq \lambda _ { l r } \cdot \epsilon \cdot c _ { a l i g n } . } \end{array}\tag{6}
$$

Proof. We begin from the setup defined in section 3.3. The change to the fast weights $\mathbf { W } _ { \mathrm { d o w n } }$ from all prior context tokens is given by $\begin{array} { r } { \Delta \mathbf { W } _ { \mathrm { d o w n } } = \lambda _ { \mathrm { l r } } \sum _ { t \in \mathrm { p r i o r } } \mathbf { v } _ { t } \mathbf { z } _ { t } ^ { \top } } \end{array}$ , where we use $\lambda _ { \mathrm { l r } }$ to denote the learning rate η for consistency with the theorem statement. The resulting change in the logit for an arbitrary token w at the query position n is:

$$
\Delta \ell _ { n } [ w ] = \mathbf { e } _ { w } ^ { \top } ( \Delta \mathbf { W } _ { \mathrm { d o w n } } ) \mathbf { z } _ { n } = \lambda _ { \mathrm { l r } } \sum _ { t \in \mathrm { p r i o r } } \mathbf { e } _ { w } ^ { \top } ( { \mathbf { v } _ { t } } \mathbf { z } _ { t } ^ { \top } ) \mathbf { z } _ { n } .\tag{7}
$$

Since $\mathbf e _ { w } ^ { \top } \mathbf v _ { t }$ and ${ \bf z } _ { t } ^ { \top } { \bf z } _ { n }$ are scalars, we can rearrange the terms to get:

$$
\Delta \ell _ { n } [ w ] = \lambda _ { \mathrm { l r } } \sum _ { t \in \mathrm { p r i o r } } ( \mathbf { e } _ { w } ^ { \top } \mathbf { v } _ { t } ) ( \mathbf { z } _ { t } ^ { \top } \mathbf { z } _ { n } ) .\tag{8}
$$

To analyze the expected change, we take the expectation over the representations. Applying the linearity of expectation, we have:

$$
\mathbb { E } [ \Delta \ell _ { n } [ w ] ] = \lambda _ { \mathrm { l r } } \sum _ { t \in \mathrm { p r i o r } } \mathbb { E } [ ( { \mathbf { e } } _ { w } ^ { \top } { \mathbf { v } } _ { t } ) ( { \mathbf { z } } _ { t } ^ { \top } { \mathbf { z } } _ { n } ) ] .\tag{9}
$$

Per our setup, the target vectors $\mathbf { v } _ { t } \ ( \mathrm { e . g . } , \ \mathbf { e } _ { x _ { t } } \ \mathrm { o r } \ \mathbf { e } _ { x _ { t + 1 } } )$ are treated as determined. Thus, we can factor them out of the expectation:

$$
\mathbb { E } [ \Delta \ell _ { n } [ w ] ] = \lambda _ { \mathrm { l r } } \sum _ { t \in \mathrm { p r i o r } } \mathbf { e } _ { w } ^ { \top } \mathbb { E } [ \mathbf { v } _ { t } \mathbf { z } _ { t } ^ { \top } \mathbf { z } _ { n } ] .\tag{10}
$$

Now, we invoke Assumption 2. It states that for the unique key position $t ^ { * }$ , we have $\mathbb { E } [ \mathbf { z } _ { t ^ { * } } ^ { \top } \mathbf { z } _ { n } ] = c _ { \mathrm { a l i g n } }$ , and for all other prior positions $t \neq t ^ { * }$ , the updates provide no information gain, which implies $\mathbb { E } [ { \bf v } _ { t } { \bf z } _ { t } ^ { \top } { \bf z } _ { n } ] = { \bf 0 }$ . This simplifies the summation to a single term corresponding to the key-value pair $( k ^ { * } , v ^ { * } )$ at position t\*:

$$
\mathbb { E } \left[ \Delta \boldsymbol { \ell } _ { n } [ w ] \right] = \lambda _ { \mathrm { l r } } \cdot \mathbb { E } \left[ \left( \mathbf { e } _ { w } ^ { \top } \mathbf { v } _ { t ^ { * } } \right) \cdot \left( \mathbf { z } _ { t ^ { * } } ^ { \top } \mathbf { z } _ { n } \right) \right] .\tag{11}
$$

We now analyze this simplified expression for the two target choices.

## Case 1: NTP-Aligned Target $( \mathbf { v } _ { t ^ { * } } = \mathbf { e } _ { x _ { t ^ { * } + 1 } } )$

First, we consider the logit of the correct token, $w = v ^ { * }$ . Substituting the target and the token into equation (11) yields:

$$
\mathbb { E } \left[ \Delta \boldsymbol { \ell } _ { n } [ \boldsymbol { v } ^ { * } ] \right] = \lambda _ { \mathrm { l r } } \cdot \mathbb { E } \left[ ( \mathbf { e } _ { v ^ { * } } ^ { \top } \mathbf { e } _ { v ^ { * } } ) \cdot ( \mathbf { z } _ { t ^ { * } } ^ { \top } \mathbf { z } _ { n } ) \right] .\tag{12}
$$

By Assumption 1, token embeddings have a non-trivial magnitude, $\lVert \mathbf { e } _ { v ^ { * } } \rVert ^ { 2 } \geq c _ { \mathrm { n o r m } } ^ { 2 }$ . This gives us the lower bound in equation (4):

$$
\begin{array} { r } { \mathbb { E } \left[ \Delta \ell _ { n } [ v ^ { * } ] \right] \geq \lambda _ { \mathrm { l r } } \cdot c _ { \mathrm { a l i g n } } \cdot c _ { \mathrm { n o r m } } ^ { 2 } . } \end{array}\tag{13}
$$